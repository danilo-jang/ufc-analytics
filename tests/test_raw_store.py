from mma_analysis.ingestion.raw_store import RawStore


def test_save_and_load_roundtrip(tmp_path):
    store = RawStore(source="fonte_teste", base_dir=tmp_path)

    store.save("events", "abc123", "<html>oi</html>", source_url="http://x/abc123")

    assert store.load("events", "abc123") == "<html>oi</html>"


def test_exists_is_false_before_save(tmp_path):
    store = RawStore(source="fonte_teste", base_dir=tmp_path)
    assert store.exists("events", "abc123") is False


def test_metadata_records_lineage(tmp_path):
    store = RawStore(source="fonte_teste", base_dir=tmp_path)
    store.save("events", "abc123", "conteudo", source_url="http://x/abc123")

    meta = store.load_metadata("events", "abc123")

    assert meta["source_url"] == "http://x/abc123"
    assert meta["content_length"] == len("conteudo")
    assert "fetched_at" in meta
    assert len(meta["content_sha256"]) == 64


def test_list_keys_ignores_metadata_files(tmp_path):
    """Regressão: .meta.json não pode aparecer como se fosse uma página."""
    store = RawStore(source="fonte_teste", base_dir=tmp_path)
    store.save("events", "bbb", "x", source_url="http://x/bbb")
    store.save("events", "aaa", "y", source_url="http://x/aaa")

    assert store.list_keys("events") == ["aaa", "bbb"]


def test_list_keys_returns_empty_for_unknown_category(tmp_path):
    store = RawStore(source="fonte_teste", base_dir=tmp_path)
    assert store.list_keys("nao_existe") == []
