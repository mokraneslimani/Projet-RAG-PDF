# -*- coding: utf-8 -*-
import os

# Documents
CHEMIN_PDF = "pdf/apprentissage.pdf"

# Chunking
TAILLE_CHUNK = 1200
CHEVAUCHEMENT_CHUNK = 150

# Retrieval
ALPHA_HYBRIDE = 0.6
N_TOP_RESULTATS = 3

# API
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
