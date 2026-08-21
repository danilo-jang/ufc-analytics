"""
Configuração central do projeto.
"""

from pathlib import Path

# __file__ = <root>/src/mma_analysis/config.py
# parents[0] = mma_analysis | parents[1] = src | parents[2] = <root>
PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"

# --- ufcstats.com ---
UFCSTATS_BASE_URL = "http://ufcstats.com"

# --- Política de requisições ---
REQUEST_DELAY_SECONDS = 1.0
REQUEST_TIMEOUT_SECONDS = 30.0
MAX_RETRIES = 3
BACKOFF_FACTOR = 2.0

USER_AGENT = "mma-analysis/0.1 (contato: seu-email@exemplo.com)"
