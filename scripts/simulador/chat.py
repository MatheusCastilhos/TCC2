# Script responsável pelo gerenciamento da sessão de anamnese.

from pathlib import Path
from time import perf_counter

from scripts.simulador.historico import registrar_mensagem
from scripts.simulador.hardware import identificar_hardware
from scripts.inferencia import INTERVALO_COLETA_S, chamar_modelo
from scripts.simulador.logs import criar_logger, encerrar_logger


# ============================================================
# GERENCIAMENTO DA SESSÃO
# ============================================================

class SessaoAnamnese:

    def __init__(
        self,
        system_prompt: str,
        modelo: str,
        caminho_historico: Path,
        nome_paciente: str,
        idade_paciente: int,
    ):

        self.modelo = modelo
        self.nome_paciente = nome_paciente
        self.idade_paciente = idade_paciente

        self.caminho_historico = caminho_historico
        self.pasta_sessao = caminho_historico.parent

        self.caminho_metricas = (
            self.pasta_sessao / "metricas.csv"
        )

        self.logger = criar_logger(
            self.pasta_sessao / "execucao.log"
        )

        self.mensagens = [
            {
                "role": "system",
                "content": system_prompt,
            }
        ]

        self.turno = 0
        self.turnos_concluidos = 0

        self.carregamento_iniciado = False
        self.modelo_pronto = False
        self.encerrada = False
        self.diagnostico_registrado = False

        self.inicio_anamnese = perf_counter()


    # ========================================================
    # INICIALIZAÇÃO
    # ========================================================

    def iniciar(self) -> None:

        if self.encerrada or self.carregamento_iniciado:
            raise RuntimeError(
                "A sessão não pode ser iniciada novamente."
            )

        self.logger.info(
            "Anamnese iniciada | sessão=%s | modelo=%s",
            self.pasta_sessao.name,
            self.modelo,
        )

        try:
            self.logger.info(
                "Hardware inicial | %s",
                identificar_hardware(),
            )

        except Exception:
            self.logger.exception(
                "Falha ao identificar informações "
                "iniciais do hardware."
            )

        self.logger.info(
            "Configuração da coleta | intervalo_s=%s | "
            "cpu=percentual_da_capacidade_total_logica | "
            "ram=soma_RSS_servidor_e_descendentes | "
            "gpu_e_vram=placa_inteira | "
            "gpu_min_duracao_s=1.0 | gpu_min_amostras=2",
            INTERVALO_COLETA_S,
        )

        self.carregamento_iniciado = True

        chamar_modelo(
            modelo=self.modelo,
            mensagens=[],
            caminho_metricas=self.caminho_metricas,
            logger=self.logger,
            etapa="carregamento_modelo",
            keep_alive=-1,
        )

        self.modelo_pronto = True

        self.logger.info(
            "Modelo pronto para entrevista."
        )


    # ========================================================
    # INTERAÇÃO COM O PACIENTE
    # ========================================================

    def responder(self, pergunta: str) -> str:

        if (
            not self.modelo_pronto
            or self.encerrada
            or self.diagnostico_registrado
        ):
            raise RuntimeError(
                "A sessão não está disponível para entrevista."
            )

        pergunta = pergunta.strip()

        if not pergunta:
            raise ValueError("A pergunta está vazia.")

        self.turno += 1

        mensagem_usuario = {
            "role": "user",
            "content": pergunta,
        }

        registrar_mensagem(
            caminho=self.caminho_historico,
            papel="Usuário",
            conteudo=pergunta,
        )

        resposta = chamar_modelo(
            modelo=self.modelo,
            mensagens=self.mensagens + [mensagem_usuario],
            caminho_metricas=self.caminho_metricas,
            logger=self.logger,
            etapa="resposta_modelo",
            keep_alive=-1,
            turno=self.turno,
        )

        texto_resposta = resposta.message.content or ""

        registrar_mensagem(
            caminho=self.caminho_historico,
            papel="Paciente",
            conteudo=texto_resposta,
        )

        self.mensagens.append(mensagem_usuario)

        self.mensagens.append({
            "role": "assistant",
            "content": texto_resposta,
        })

        if texto_resposta.strip():
            self.turnos_concluidos += 1

        return texto_resposta


    # ========================================================
    # CONCLUSÃO DIAGNÓSTICA
    # ========================================================

    def registrar_diagnostico(
        self,
        diagnostico: str | None = None,
    ) -> None:

        if self.encerrada or not self.modelo_pronto:
            raise RuntimeError("A sessão não está ativa.")

        if self.diagnostico_registrado:
            raise RuntimeError(
                "O diagnóstico final já foi registrado."
            )

        if self.turnos_concluidos == 0:
            raise ValueError(
                "Não existe uma entrevista válida."
            )

        # None representa a opção explícita "Não sei".
        sem_hipotese = diagnostico is None

        if sem_hipotese:
            diagnostico = (
                "O entrevistador não soube formular "
                "uma hipótese diagnóstica."
            )

        elif not diagnostico.strip():
            raise ValueError("O diagnóstico está vazio.")

        registrar_mensagem(
            caminho=self.caminho_historico,
            papel="Diagnóstico final do entrevistador",
            conteudo=diagnostico.strip(),
        )

        self.diagnostico_registrado = True

        self.logger.info(
            "Conclusão diagnóstica registrada | "
            "hipotese_informada=%s",
            not sem_hipotese,
        )


    # ========================================================
    # ENCERRAMENTO DA SESSÃO
    # ========================================================

    def encerrar(
        self,
        status: str = "sucesso",
        motivo: str = "anamnese_finalizada",
    ) -> None:

        if self.encerrada:
            return

        self.encerrada = True
        self.modelo_pronto = False

        try:

            if self.carregamento_iniciado:

                try:
                    chamar_modelo(
                        modelo=self.modelo,
                        mensagens=[],
                        caminho_metricas=self.caminho_metricas,
                        logger=self.logger,
                        etapa="descarregamento_modelo",
                        keep_alive=0,
                    )

                    self.logger.info(
                        "Descarregamento concluído."
                    )

                except (Exception, KeyboardInterrupt) as erro:

                    self.logger.exception(
                        "Falha na etapa de descarregamento."
                    )

                    if status == "sucesso":
                        status = (
                            "interrompido"
                            if isinstance(erro, KeyboardInterrupt)
                            else "erro"
                        )

                        motivo = "descarregamento_incompleto"

            duracao_anamnese_s = (
                perf_counter() - self.inicio_anamnese
            )

            self.logger.info(
                "Anamnese encerrada | status=%s | motivo=%s | "
                "turnos_recebidos=%s | turnos_concluidos=%s | "
                "duracao_anamnese_s=%.3f",
                status,
                motivo,
                self.turno,
                self.turnos_concluidos,
                duracao_anamnese_s,
            )

        finally:
            encerrar_logger(self.logger)


# ============================================================
# INTERFACE DE TERMINAL
# ============================================================

def iniciar_chat(
    system_prompt: str,
    modelo: str,
    caminho_historico: Path,
    nome_paciente: str,
    idade_paciente: int,
) -> None:

    sessao = SessaoAnamnese(
        system_prompt=system_prompt,
        modelo=modelo,
        caminho_historico=caminho_historico,
        nome_paciente=nome_paciente,
        idade_paciente=idade_paciente,
    )

    status = "sucesso"
    motivo = "/sair"

    try:

        print("Carregando o modelo...")

        sessao.iniciar()

        print("\nChat pronto.")
        print("-" * 50)
        print(f"Paciente: {nome_paciente}")
        print(f"Idade: {idade_paciente} anos")
        print("-" * 50)
        print("Digite /sair para finalizar a anamnese.")
        print("Digite /fuga para registrar quebra de personagem.")

        while True:

            pergunta = input("\n>>> ").strip()

            if pergunta.lower() == "/sair":
                break

            if pergunta.lower() == "/fuga":
                status = "interrompido"
                motivo = "fuga_do_personagem"
                print("Quebra de personagem registrada.")
                return

            if not pergunta:
                continue

            resposta = sessao.responder(pergunta)

            print(f"\nPaciente: {resposta}")

        print("\nAnamnese finalizada.")

        if sessao.turnos_concluidos == 0:
            motivo = "sem_entrevista"
            print("Nenhuma entrevista foi realizada.")
            return

        while True:

            diagnostico = input(
                "\nQual é o seu diagnóstico final?\n"
                "Digite /naosei caso não saiba responder.\n"
            ).strip()

            if diagnostico:
                break

        sessao.registrar_diagnostico(
            None
            if diagnostico.lower() == "/naosei"
            else diagnostico
        )

        print("\nConclusão registrada.")

    except (KeyboardInterrupt, EOFError) as erro:

        status = "interrompido"
        motivo = type(erro).__name__

        sessao.logger.info(
            "Anamnese interrompida | motivo=%s",
            motivo,
        )

    except Exception as erro:

        status = "erro"
        motivo = f"{type(erro).__name__}: {erro}"

        sessao.logger.exception(
            "Falha na anamnese | turno=%s",
            sessao.turno,
        )

        print(f"\nErro na anamnese: {motivo}")

    finally:

        print("\nEncerrando o chat...")

        sessao.encerrar(
            status=status,
            motivo=motivo,
        )

        print("\nConversa encerrada.")