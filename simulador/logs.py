import logging
from pathlib import Path


def criar_logger(caminho: Path) -> logging.Logger:
    logger = logging.getLogger(f"tcc2.{caminho.parent.name}")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    if not logger.handlers:
        handler = logging.FileHandler(
            caminho,
            mode="a",
            encoding="utf-8"
        )

        formato = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(message)s"
        )

        handler.setFormatter(formato)
        logger.addHandler(handler)

    return logger


def encerrar_logger(logger: logging.Logger) -> None:
    for handler in logger.handlers.copy():
        logger.removeHandler(handler)
        handler.close()