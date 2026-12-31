import shutil
from pathlib import Path

import pytest

from fasilitas_umum.__main__ import main

RAW_DIR = Path(__file__).parents[1] / "data" / "raw"


def test_one_command_creates_every_output(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    shutil.copytree(RAW_DIR, tmp_path / "data" / "raw")
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("DATABASE_URL", raising=False)

    main()

    outputs = {path.name for path in tmp_path.rglob("*") if path.parent.name != "raw"}
    assert {"kelurahan.csv", "fasilitas.csv", "catatan_pembersihan.csv"} <= outputs
    assert {"uji_statistik.csv", "prioritas_kelurahan.csv", "jenis_tidak_tersedia.csv"} <= outputs
    assert len(list((tmp_path / "reports" / "figures").glob("*.png"))) == 8
