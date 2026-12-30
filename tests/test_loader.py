from pathlib import Path

import pandas as pd
import pytest

from fasilitas_umum import DataLoader
from fasilitas_umum.exceptions import DatasetNotFoundError, SchemaMismatchError
from fasilitas_umum.schemas import DatasetSchema

RAW_DIR = Path(__file__).parents[1] / "data" / "raw"
SCHEMA = DatasetSchema("contoh.csv", text_columns=("kode",), numeric_columns=("jumlah",))


def write_csv(folder: Path, content: str) -> None:
    (folder / SCHEMA.filename).write_text(content, encoding="utf-8")


def test_code_keeps_leading_zero(tmp_path: Path) -> None:
    write_csv(tmp_path, "kode,jumlah\n0012,5\n")

    frame = DataLoader(tmp_path).load(SCHEMA)

    assert frame["kode"].tolist() == ["0012"]


def test_byte_order_mark_is_not_part_of_column_name(tmp_path: Path) -> None:
    write_csv(tmp_path, "\ufeffkode,jumlah\n1,5\n")

    frame = DataLoader(tmp_path).load(SCHEMA)

    assert list(frame.columns) == ["kode", "jumlah"]


def test_dirty_rows_are_left_as_they_are(tmp_path: Path) -> None:
    write_csv(tmp_path, "kode,jumlah\n1,5\n1,5\n2,\n")

    frame = DataLoader(tmp_path).load(SCHEMA)

    assert len(frame) == 3
    assert frame["jumlah"].isna().sum() == 1


def test_missing_file_is_reported(tmp_path: Path) -> None:
    with pytest.raises(DatasetNotFoundError, match="contoh.csv"):
        DataLoader(tmp_path).load(SCHEMA)


def test_missing_column_is_named(tmp_path: Path) -> None:
    write_csv(tmp_path, "kode\n1\n")

    with pytest.raises(SchemaMismatchError, match="jumlah"):
        DataLoader(tmp_path).load(SCHEMA)


def test_text_in_numeric_column_is_rejected(tmp_path: Path) -> None:
    write_csv(tmp_path, "kode,jumlah\n1,banyak\n")

    with pytest.raises(SchemaMismatchError, match="jumlah"):
        DataLoader(tmp_path).load(SCHEMA)


def test_real_datasets_have_expected_size() -> None:
    data = DataLoader(RAW_DIR).load_all()

    assert len(data.regions) == 44
    assert len(data.population) == 40
    assert len(data.facilities) == 918
    assert pd.api.types.is_string_dtype(data.facilities["kode_desa"])
