# Script que contém funções para criar e registrar o histórico de uma sessão de simulação, incluindo a criação de pastas e arquivos para
# armazenar o prontuário do paciente e as mensagens trocadas durante a sessão.

import json
from datetime import datetime
from pathlib import Path

# Função auxiliar para criar uma nova pasta de sessão dentro da pasta de registros, garantindo que o nome da pasta seja único.
def _criar_pasta_sessao(pasta_registros: Path) -> Path:
    pasta_registros.mkdir(parents=True, exist_ok=True)

    numeros = []

    for pasta in pasta_registros.glob("sessao_[0-9]*"):
        numero_texto = pasta.name.removeprefix("sessao_")

        if pasta.is_dir() and numero_texto.isdecimal():
            numeros.append(int(numero_texto))

    numero = max(numeros, default=0) + 1

    while True:
        pasta_sessao = pasta_registros / f"sessao_{numero:03d}"

        try:
            pasta_sessao.mkdir()

        except FileExistsError:
            numero += 1

        else:
            return pasta_sessao

# Função para criar o histórico de uma sessão, incluindo a criação de arquivos para armazenar o prontuário do paciente e as mensagens trocadas.
def criar_historico(pasta_registros: Path, modelo: str, caso: str, prontuario: dict) -> Path:
    pasta_sessao = _criar_pasta_sessao(pasta_registros)
    inicio = datetime.now().astimezone()

    caminho_prontuario = pasta_sessao / "prontuario_oculto.json"

    with open(caminho_prontuario, "x", encoding="utf-8") as arquivo:
        json.dump(
            prontuario,
            arquivo,
            ensure_ascii=False,
            indent=2,
        )
        arquivo.write("\n")

    caminho_historico = pasta_sessao / "conversa.txt"

    with open(caminho_historico, "x", encoding="utf-8") as arquivo:
        arquivo.write(f"Sessão: {pasta_sessao.name}\n")
        arquivo.write(f"Início: {inicio.isoformat()}\n")
        arquivo.write(f"Modelo: {modelo}\n")
        arquivo.write(f"Caso: {caso}\n\n")

    return caminho_historico

# Função para registrar uma mensagem no histórico da sessão, incluindo a data e hora, o papel do remetente e o conteúdo da mensagem.
def registrar_mensagem(caminho: Path, papel: str, conteudo: str) -> None:
    horario = datetime.now().astimezone().isoformat(timespec="milliseconds")

    with open(caminho, "a", encoding="utf-8") as arquivo:
        arquivo.write(f"[{horario}] {papel}\n")
        arquivo.write(f"{conteudo}\n\n")

# Função para registrar eventos de auditoria dos modelos de IA.
def registrar_auditoria(pasta_sessao: Path, evento: str, dados: dict) -> None:

    caminho = pasta_sessao / "auditoria_ia.jsonl"

    registro = {
        "horario": datetime.now().astimezone().isoformat(
            timespec="milliseconds"
        ),
        "evento": evento,
        "dados": dados,
    }

    with caminho.open("a", encoding="utf-8") as arquivo:
        arquivo.write(
            json.dumps(registro, ensure_ascii=False) + "\n"
        )