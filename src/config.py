"""
Configuration centralisee : chargement des variables d'environnement.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Charge .env depuis la racine du projet
_ENV_PATH = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(_ENV_PATH)


def get_api_key() -> str:
    """Retourne la cle API Anthropic, ou leve une erreur explicite."""
    key = os.getenv("ANTHROPIC_API_KEY")
    if not key:
        raise RuntimeError(
            "ANTHROPIC_API_KEY introuvable. Verifie que .env existe a la racine "
            "et contient ANTHROPIC_API_KEY=sk-ant-..."
        )
    if not key.startswith("sk-ant-"):
        raise RuntimeError(
            f"ANTHROPIC_API_KEY invalide (commence par '{key[:8]}...'). "
            "Format attendu : sk-ant-api03-..."
        )
    return key

def get_model() -> str:
    return os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-6")