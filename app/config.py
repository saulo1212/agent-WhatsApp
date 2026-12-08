import os
from math import isfinite
from pathlib import Path

from dotenv import load_dotenv

RAIZ_PROJETO = Path(__file__).resolve().parents[1]
load_dotenv(RAIZ_PROJETO / ".env")

WAHA_URL = (os.getenv("WAHA_URL", "").strip() or "http://localhost:3000").rstrip("/")
WAHA_API_KEY = os.getenv("WAHA_API_KEY", "")
BUFFER_SEGUNDOS = float(os.getenv("BUFFER_SEGUNDOS") or "2")
if not isfinite(BUFFER_SEGUNDOS) or BUFFER_SEGUNDOS < 0:
    raise ValueError("BUFFER_SEGUNDOS deve ser um número finito e não negativo.")
