"""
Persistência da camada RAW
"""

import hashlib
import json
import logging
from datetime import UTC, datetime
from pathlib import Path

from mma_analysis import config

logger = logging.getLogger(__name__)


class RawStore:
    """Armazena páginas brutas em data/raw/<source>/<category>/<key>.html.

    Cada página tem um arquivo irmão <key>.meta.json com a linhagem:
    URL de origem, timestamp de coleta e hash do conteúdo.
    """

    def __init__(self, source: str, base_dir: Path = config.RAW_DIR) -> None:
        self._root = base_dir / source

    def path_for(self, category: str, key: str) -> Path:
        return self._root / category / f"{key}.html"

    def _meta_path_for(self, category: str, key: str) -> Path:
        return self._root / category / f"{key}.meta.json"

    def exists(self, category: str, key: str) -> bool:
        """Indica se a página já foi coletada (usado para pular refetch)."""
        return self.path_for(category, key).is_file()

    def save(self, category: str, key: str, content: str, source_url: str) -> Path:
        """Grava o conteúdo e seus metadados. Sobrescreve se já existir."""
        path = self.path_for(category, key)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

        metadata = {
            "source_url": source_url,
            "fetched_at": datetime.now(UTC).isoformat(),
            "content_sha256": hashlib.sha256(content.encode("utf-8")).hexdigest(),
            "content_length": len(content),
        }
        self._meta_path_for(category, key).write_text(
            json.dumps(metadata, indent=2), encoding="utf-8"
        )

        logger.debug("Salvo %s/%s (%d bytes)", category, key, len(content))
        return path

    def load(self, category: str, key: str) -> str:
        """Lê o conteúdo bruto já coletado."""
        return self.path_for(category, key).read_text(encoding="utf-8")

    def load_metadata(self, category: str, key: str) -> dict:
        return json.loads(self._meta_path_for(category, key).read_text(encoding="utf-8"))

    def list_keys(self, category: str) -> list[str]:
        """Lista as chaves já coletadas numa categoria, ordenadas."""
        directory = self._root / category
        if not directory.is_dir():
            return []
        return sorted(p.stem for p in directory.glob("*.html"))
