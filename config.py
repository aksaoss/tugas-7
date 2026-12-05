import os
from dotenv import load_dotenv

# Memuat variabel dari berkas .env ke lingkungan sistem (saat berjalan lokal)
load_dotenv()


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY")
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY")

    # Mode debug aktif hanya jika FLASK_DEBUG bernilai "1"
    FLASK_DEBUG = os.environ.get("FLASK_DEBUG", "0") == "1"

    # Praktik keamanan cookie session sesuai standar Pertemuan 13
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = (
        os.environ.get("SESSION_COOKIE_SECURE", "False").lower() == "true"
    )