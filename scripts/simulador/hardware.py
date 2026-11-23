# Script que contém funções para identificar o hardware disponível, localizar o servidor Ollama, monitorar o uso de CPU, RAM e GPU
# durante a execução do modelo, e coletar métricas de desempenho.

import psutil
import pynvml
from math import isfinite
from threading import Event, Thread
from time import perf_counter, time



MIB = 1024**2 # Definição de uma constante para conversão de bytes para Mebibytes.

# Definição dos campos que serão coletados sobre o hardware durante a execução do modelo.
CAMPOS_HARDWARE = (
    "gpu_uso_medio_pct",
    "vram_max_mib",
    "cpu_ollama_medio_pct",
    "ram_ollama_max_mib",
)

# Função para identificar o hardware disponível, incluindo informações sobre a GPU, driver NVIDIA, VRAM, CPU e RAM.
def identificar_hardware() -> dict:
    pynvml.nvmlInit()

    try:
        gpu = pynvml.nvmlDeviceGetHandleByIndex(0)
        memoria = pynvml.nvmlDeviceGetMemoryInfo(gpu)
        utilizacao = pynvml.nvmlDeviceGetUtilizationRates(gpu)

        return {
            "gpu_nome": pynvml.nvmlDeviceGetName(gpu),
            "driver_nvidia": pynvml.nvmlSystemGetDriverVersion(),
            "vram_total_mib": memoria.total / MIB,
            "vram_inicial_mib": memoria.used / MIB,
            "gpu_uso_inicial_pct": utilizacao.gpu,
            "cpu_logicos": psutil.cpu_count(logical=True),
            "ram_total_mib": psutil.virtual_memory().total / MIB,
        }

    finally:
        pynvml.nvmlShutdown()

# Função para localizar o processo do servidor Ollama em execução, verificando a porta especificada e garantindo que o processo seja realmente do Ollama.
def localizar_servidor_ollama(porta: int = 11434) -> psutil.Process:
    # Identificação por porta e PID, sem depender do estado TCP.
    pids = {
        conexao.pid
        for conexao in psutil.net_connections(kind="tcp")
        if conexao.laddr
        and conexao.laddr.port == porta
        and conexao.pid is not None
        and conexao.pid > 0
    }

    if not pids:
        raise RuntimeError(
            f"Não encontrei o servidor Ollama na porta {porta}."
        )

    if len(pids) > 1:
        raise RuntimeError(
            f"Encontrei mais de um processo usando a porta {porta}."
        )

    servidor = psutil.Process(pids.pop())
    nome = servidor.name()

    if "ollama" not in nome.lower():
        raise RuntimeError(
            f"O processo da porta {porta} não parece ser do Ollama: {nome}"
        )

    return servidor

# Função para listar todos os processos do Ollama, incluindo o servidor e seus filhos, de forma recursiva.
def listar_processos_ollama(servidor: psutil.Process) -> list[psutil.Process]:
    return [servidor, *servidor.children(recursive=True)]

# Função para ler os recursos utilizados pelo Ollama, incluindo RAM e tempos de CPU, somando os valores de todos os processos relacionados ao servidor.
def ler_recursos_ollama(servidor: psutil.Process) -> dict:
    ram_total_bytes = 0
    cpu_tempos_s = {}

    for processo in listar_processos_ollama(servidor):
        try:
            with processo.oneshot():
                identificador = (processo.pid, processo.create_time())
                memoria = processo.memory_info()
                tempos = processo.cpu_times()

            ram_total_bytes += memoria.rss
            cpu_tempos_s[identificador] = tempos.user + tempos.system

        except psutil.NoSuchProcess:
            continue

    if not cpu_tempos_s:
        raise RuntimeError("Nenhum processo do Ollama pôde ser consultado.")

    return {
        "ram_ollama_mib": ram_total_bytes / MIB,
        "cpu_tempos_s": cpu_tempos_s,
    }

# ColetorHardware: Acompanha os recursos durante uma chamada ao modelo, coletando métricas de desempenho de CPU, RAM e GPU em intervalos regulares.
class ColetorHardware:

    # Inicializa o coletor de hardware, configurando o processo do servidor Ollama e o intervalo de coleta de métricas.
    def __init__(self, servidor: psutil.Process, intervalo_s: float = 0.2):
        if not isfinite(intervalo_s) or intervalo_s <= 0:
            raise ValueError("O intervalo deve ser positivo e finito.")

        self.intervalo_s = intervalo_s
        self.duracao_s = None
        self.erros = []

        self._servidor = servidor
        self._parar = Event()
        self._coleta_encerrada = Event()
        self._thread = None
        self._nvml_ativa = False
        self._inicio = None
        self._resultado = None

        self._cpu_tempos = {}
        self._cpu_consumida_s = 0.0
        self._gpu_soma = 0.0
        self._gpu_amostras = 0
        self._ram_max_mib = 0.0
        self._vram_max_mib = 0.0

    # Inicia a coleta de métricas de hardware.
    def iniciar(self) -> None:
        if self._inicio is not None or self._resultado is not None:
            raise RuntimeError("Crie um novo coletor para cada chamada ao modelo.")

        try:
            self._cpu_logicos = psutil.cpu_count(logical=True)

            if not self._cpu_logicos:
                raise RuntimeError("Não consegui identificar o número de CPUs lógicas.")

            pynvml.nvmlInit()
            self._nvml_ativa = True
            self._gpu = pynvml.nvmlDeviceGetHandleByIndex(0)

            # Estabelece a leitura inicial dos recursos.
            self._amostrar(medir_gpu=False)

            self._inicio_epoch = time()
            self._inicio = perf_counter()

            self._thread = Thread(target=self._executar, daemon=True,)
            self._thread.start()

        except (Exception, KeyboardInterrupt) as erro:
            self.erros.append(f"Inicialização: {type(erro).__name__}: {erro}")
            self.encerrar()

            if isinstance(erro, KeyboardInterrupt):
                raise

    # Função interna para amostrar os recursos de hardware, incluindo CPU, RAM e GPU, atualizando os valores máximos e médias conforme necessário.
    def _amostrar(self, medir_gpu: bool = True) -> None:
        recursos = ler_recursos_ollama(self._servidor)
        tempos_atuais = recursos["cpu_tempos_s"]

        # Na primeira leitura, apenas estabelecemos a referência.
        if self._inicio is not None:
            for identificador, atual in tempos_atuais.items():
                anterior = self._cpu_tempos.get(identificador)

                if anterior is None:
                    criado_durante_coleta = (identificador[1] >= self._inicio_epoch)
                    anterior = 0.0 if criado_durante_coleta else atual

                self._cpu_consumida_s += max(atual - anterior, 0.0)

        self._cpu_tempos.update(tempos_atuais)

        memoria_gpu = pynvml.nvmlDeviceGetMemoryInfo(self._gpu)

        self._ram_max_mib = max(self._ram_max_mib, recursos["ram_ollama_mib"])
        self._vram_max_mib = max(self._vram_max_mib, memoria_gpu.used / MIB)

        if medir_gpu:
            utilizacao = pynvml.nvmlDeviceGetUtilizationRates(self._gpu)
            self._gpu_soma += utilizacao.gpu
            self._gpu_amostras += 1

    # Função interna que executa a coleta de métricas em um loop, aguardando o intervalo especificado entre as amostras.
    def _executar(self) -> None:
        try:
            while not self._parar.wait(self.intervalo_s):
                self._amostrar()

        except Exception as erro:
            self.erros.append(f"Coleta: {type(erro).__name__}: {erro}")

        finally:
            self._coleta_encerrada.set()

    # Encerra a coleta de métricas de hardware, retornando um dicionário com os resultados coletados.
    def encerrar(self) -> dict:
        if self._resultado is not None:
            return self._resultado.copy()

        interrupcao = None
        self._parar.set()

        if self._thread is not None and self._thread.ident is not None:
            while True:
                try:
                    terminou = self._coleta_encerrada.wait(timeout=0.1)

                    if terminou:
                        self._thread.join()
                        break

                except KeyboardInterrupt as erro:
                    if interrupcao is None:
                        interrupcao = erro
                        self.erros.append("Encerramento: KeyboardInterrupt")

        try:
            if self._inicio is not None and not self.erros:
                self._amostrar(medir_gpu=False)

        except (Exception, KeyboardInterrupt) as erro:
            self.erros.append(f"Leitura final: {type(erro).__name__}: {erro}")

            if isinstance(erro, KeyboardInterrupt):
                if interrupcao is None:
                    interrupcao = erro

        finally:
            if self._inicio is not None:
                self.duracao_s = perf_counter() - self._inicio

            if self._nvml_ativa:
                try:
                    pynvml.nvmlShutdown()

                except (Exception, KeyboardInterrupt) as erro:
                    self.erros.append(f"NVML: {type(erro).__name__}: {erro}")

                    if isinstance(erro, KeyboardInterrupt):
                        if interrupcao is None:
                            interrupcao = erro

                finally:
                    self._nvml_ativa = False

        resultado = dict.fromkeys(CAMPOS_HARDWARE)

        if not self.erros and self.duracao_s:
            resultado.update({
                "vram_max_mib": self._vram_max_mib,
                "ram_ollama_max_mib": self._ram_max_mib,
                "cpu_ollama_medio_pct": (100 * self._cpu_consumida_s / (self.duracao_s * self._cpu_logicos)),
            })

            if self.duracao_s >= 1.0 and self._gpu_amostras >= 2:
                resultado["gpu_uso_medio_pct"] = (self._gpu_soma / self._gpu_amostras)

        self._resultado = resultado

        if interrupcao is not None:
            raise interrupcao

        return resultado.copy()