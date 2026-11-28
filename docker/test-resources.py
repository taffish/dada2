"""Offline resource contract regression in one isolated temporary directory."""
import importlib.util
import json
import os
from pathlib import Path
import tempfile
from unittest.mock import patch
from resource_fixture import create

spec = importlib.util.spec_from_file_location("helper", Path(__file__).with_name("dada2-resources.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def rejected(function):
    try:
        function()
    except (ValueError, OSError) as exc:
        assert str(exc)
        return
    raise AssertionError("bad resource accepted")


with tempfile.TemporaryDirectory(prefix="dada2-contract-") as tmp:
    base = Path(tmp)
    rec = create(base)
    root = base / "root"
    rejected(lambda: mod.install(root, rec))
    mod.install(root, rec, base / "archive")
    mod.install(root, rec, base / "archive")
    mod.verify_root(root)
    member = root / rec["id"]
    before = {p.name: mod.digest(p) for p in member.iterdir()}
    assert member.stat().st_mode & 0o777 == 0o755
    assert all(p.stat().st_mode & 0o777 == 0o644 for p in member.iterdir())
    bad = dict(rec, id="second-v1")
    for filename in ("READY", "SHA256SUMS", "recipe.json", rec["filename"], "RESOURCE_LICENSE.txt"):
        p = member / filename
        original = p.read_bytes()
        p.write_bytes(b"corrupt")
        rejected(lambda: mod.verify_root(root))
        rejected(lambda: mod.install(root, bad, base / "archive", force=True))
        assert not (root / bad["id"]).exists()
        assert p.read_bytes() == b"corrupt"
        p.write_bytes(original)
    cache = base / ".root.dada2-cache"
    blob = cache / (rec["checksum"].replace(":", "-") + ".download")
    partial = blob.with_suffix(".partial")
    blob.unlink()
    partial.touch()
    mod.install(root, bad, base / "archive")
    assert not partial.exists()
    mod.install(root, bad, base / "archive")
    third = dict(rec, id="third-v1")
    blob.write_bytes(b"bad-cache")
    rejected(lambda: mod.install(root, third, base / "archive"))
    mod.install(root, third, base / "archive", force=True)
    mod.verify_root(root)
    with patch.object(mod.shutil, "disk_usage", return_value=type("Disk", (), {"free": 0})()):
        rejected(lambda: mod.install(root, dict(rec, id="no-space"), base / "archive"))
    assert not (root / "no-space").exists()
    sibling = root / "dangling"
    sibling.symlink_to(base / "missing")
    rejected(lambda: mod.verify_root(root))
    rejected(lambda: mod.install(root, dict(rec, id="fourth-v1"), base / "archive", force=True))
    assert sibling.is_symlink()
    sibling.unlink()
    assert before == {p.name: mod.digest(p) for p in member.iterdir()}
    for key, value in (("size", True), ("checksum", "sha256:bad"), ("filename", "../escape.fa"),
                       ("url", "http://example.invalid/a.fa"), ("license", ""), ("purpose", "other")):
        rejected(lambda key=key, value=value: mod.recipe_check(dict(rec, **{key: value})))
    for item in mod.catalog().values():
        mod.recipe_check(item)
        rejected(lambda item=item: mod.recipe_check(dict(item, size=item["size"] + 1)))
print("DADA2_RESOURCE_CONTRACT_PASS")
