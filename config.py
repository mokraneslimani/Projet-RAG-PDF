# -*- coding: utf-8 -*-
import os

from dotenv import load_dotenv

load_dotenv()


def _get_int(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return default
    return int(value)


def _get_float(name: str, default: float) -> float:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return default
    return float(value)


# RAG
TAILLE_CHUNK = _get_int("TAILLE_CHUNK", 1200)
CHEVAUCHEMENT_CHUNK = _get_int("CHEVAUCHEMENT_CHUNK", 150)
ALPHA_HYBRIDE = _get_float("ALPHA_HYBRIDE", 0.6)
N_TOP_RESULTATS = _get_int("N_TOP_RESULTATS", 3)

# Web
HOST = os.getenv("HOST") or "127.0.0.1"
PORT = _get_int("PORT", 8000)
