import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-me")
    DEBUG = os.environ.get("FLASK_DEBUG", "0") == "1"
    PORT = int(os.environ.get("PORT", "5000"))
    HOST = os.environ.get("HOST", "0.0.0.0")
    DATABASE_PATH = os.environ.get("DATABASE_PATH", str(BASE_DIR / "loja.db"))
    APP_VERSION = "1.0.0"
    ENVIRONMENT = os.environ.get("APP_ENV", "development")

    CATEGORIAS_VALIDAS = (
        "informatica",
        "moveis",
        "vestuario",
        "geral",
        "eletronicos",
        "livros",
    )
    STATUS_PEDIDO = ("pendente", "aprovado", "enviado", "entregue", "cancelado")
    NOME_MIN = 2
    NOME_MAX = 200
    DISCOUNT_TIERS = ((10000, 0.10), (5000, 0.05), (1000, 0.02))
