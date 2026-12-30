from math import nan
from pathlib import Path

import pandas as pd
import pytest

from fasilitas_umum import CleanDatasets, DataCleaner, DataLoader, RawDatasets

RAW_DIR = Path(__file__).parents[1] / "data" / "raw"


@pytest.fixture
def raw() -> RawDatasets:
    """Data kecil yang memuat setiap jenis masalah satu kali."""
    regions = pd.DataFrame(
        {
            "kode_desa": ["01", "02", "02"],
            "nama_kecamatan": ["GUBENG", "gubeng", "gubeng"],
            "nama_kelurahan": ["MOJO", None, None],
            "jumlah_penduduk": [100.0, None, None],
            "latitude_pusat": [-7.27, None, None],
            "longitude_pusat": [112.75, 112.76, 112.76],
        }
    ).astype({"kode_desa": "string", "nama_kecamatan": "string", "nama_kelurahan": "string"})
    population = pd.DataFrame(
        {
            "kode_desa": pd.array(["01", "02"], dtype="string"),
            "jumlah_penduduk": [100.0, 200.0],
            "laki_laki": [40.0, 90.0],
            "perempuan": [60.0, 110.0],
            "luas_wilayah": [1.0, 2.0],
        }
    )
    text: dict[str, list[str | None]] = {
        "id_lokasi": ["A", "B", "C", "D", "D", "E"],
        "kode_desa": ["01", "02", "99", "02", "02", "02"],
        "nama_lokasi": [
            "Pasar Mojo 1",
            "Tempat Ibadah Airlangga 2",
            "Taman Airlangga 3",
            None,
            None,
            "Tempat Ibadah Airlangga 2",
        ],
        "jenis_lokasi": ["pasar", "TEMPAT IBADAH", "TAMAN", "PASAR", "PASAR", "TEMPAT IBADAH"],
        "alamat": ["JL. A", None, "JL. C", "JL. D", "JL. D", "JL. E"],
    }
    facilities = pd.DataFrame(text, dtype="string").assign(
        latitude=[99.0, -7.28, -7.30, -7.26, -7.26, -7.24],
        longitude=[112.75, 200.0, 112.76, nan, nan, 112.77],
        kapasitas=[10.0, 20.0, nan, 40.0, 40.0, 50.0],
    )
    return RawDatasets(regions=regions, population=population, facilities=facilities)


@pytest.fixture
def clean(raw: RawDatasets) -> CleanDatasets:
    return DataCleaner(raw).clean()


@pytest.fixture(scope="session")
def real_clean() -> CleanDatasets:
    return DataCleaner(DataLoader(RAW_DIR).load_all()).clean()
