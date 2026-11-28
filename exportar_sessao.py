# Exporta os registros de uma ou mais sessões para um único arquivo TXT.
import argparse
from pathlib import Path


PASTA_REGISTROS = Path(__file__).resolve().parent / "registros"
PASTA_EXPORTACOES = PASTA_REGISTROS / "exportacoes"

ARQUIVOS = (
    "prontuario_oculto.json",
    "conversa.txt",
    "metricas.csv",
    "execucao.log",
    "auditoria_ia.jsonl",
)


def exportar_sessoes(numeros: list[int]) -> Path:
    sessoes = [f"sessao_{numero:03d}" for numero in dict.fromkeys(numeros)]
    for sessao in sessoes:
        if not (PASTA_REGISTROS / sessao).is_dir():
            raise FileNotFoundError(f"Sessão não encontrada: {sessao}")

    partes = []
    for sessao in sessoes:
        partes.append(f"\n{'=' * 72}\nSESSÃO: {sessao}\n{'=' * 72}\n")
        for nome in ARQUIVOS:
            caminho = PASTA_REGISTROS / sessao / nome
            partes.append(f"\n{'-' * 72}\nARQUIVO: {sessao}/{nome}\n{'-' * 72}\n")
            if caminho.is_file():
                partes.append(caminho.read_text(encoding="utf-8"))
            else:
                partes.append("[ARQUIVO NÃO ENCONTRADO]\n")
                print(f"Aviso: {sessao}/{nome} não encontrado.")
            partes.append("\n")

    PASTA_EXPORTACOES.mkdir(parents=True, exist_ok=True)
    nome_saida = "sessoes_" + "_".join(s.removeprefix("sessao_") for s in sessoes)
    if len(sessoes) == 1:
        nome_saida = sessoes[0]
    caminho_saida = PASTA_EXPORTACOES / f"{nome_saida}.txt"
    caminho_saida.write_text("".join(partes), encoding="utf-8")
    return caminho_saida


def main() -> None:
    parser = argparse.ArgumentParser(description="Consolida registros de sessões em TXT.")
    parser.add_argument("sessoes", nargs="+", type=int, help="Números das sessões (ex.: 034 035)")
    args = parser.parse_args()
    if any(numero < 1 for numero in args.sessoes):
        parser.error("Os números das sessões devem ser positivos.")
    try:
        caminho = exportar_sessoes(args.sessoes)
    except (OSError, UnicodeError) as erro:
        parser.exit(1, f"Erro na exportação: {erro}\n")
    print(f"Exportação concluída: {caminho}")


if __name__ == "__main__":
    main()
