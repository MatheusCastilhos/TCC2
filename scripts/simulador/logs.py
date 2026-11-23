# Script que contém funções para criar e configurar um logger para registrar informações de simulação em arquivos de log.

import logging
from pathlib import Path

# Função para criar e configurar um logger que registra mensagens em um arquivo de log específico.
def criar_logger(caminho: Path) -> logging.Logger:
    logger = logging.getLogger(f"tcc2.{caminho.parent.name}")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    if not logger.handlers:
        handler = logging.FileHandler(caminho, mode="a", encoding="utf-8")

        formato = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")

        handler.setFormatter(formato)
        logger.addHandler(handler)

    return logger

# Função para encerrar o logger, removendo e fechando todos os manipuladores associados a ele.
def encerrar_logger(logger: logging.Logger) -> None:
    for handler in logger.handlers.copy():
        logger.removeHandler(handler)
        handler.close()