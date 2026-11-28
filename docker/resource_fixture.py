"""Tiny synthetic taxonomy fixture; no production or scientific claims."""
import hashlib
import json
from pathlib import Path


def create(base):
    base = Path(base)
    archive = base / "archive"
    archive.mkdir(exist_ok=True)
    data = b">Bacteria;Synthetic;Fixture;Order;Family;Genus;\nACGTACGTACGTACGTACGTACGTACGTACGTACGT\n"
    path = archive / "fixture.fa"
    path.write_bytes(data)
    rec = dict(id="fixture-v1", version="1", filename=path.name,
               url="https://example.invalid/fixture.fa", checksum="sha256:" + hashlib.sha256(data).hexdigest(),
               size=len(data), license="CC0-1.0", attribution="TAFFISH synthetic test only",
               purpose="assignTaxonomy")
    (base / "recipe.json").write_text(json.dumps(rec))
    return rec
