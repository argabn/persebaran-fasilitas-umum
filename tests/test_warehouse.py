import os
from collections.abc import Iterator
from dataclasses import replace

import pandas as pd
import psycopg
import pytest
from psycopg.conninfo import make_conninfo

from fasilitas_umum import (
    CleanDatasets,
    DataIntegrator,
    FacilityAnalyzer,
    IntegratedDatasets,
    WarehouseLoader,
)

SERVER = os.getenv("TEST_DATABASE_URL", "")
pytestmark = pytest.mark.skipif(not SERVER, reason="TEST_DATABASE_URL belum diisi")


@pytest.fixture
def database_url() -> Iterator[str]:
    """Schema kosong khusus tes, supaya data asli di database tidak tersentuh."""
    with psycopg.connect(SERVER, autocommit=True) as connection:
        connection.execute("DROP SCHEMA IF EXISTS uji CASCADE")
        connection.execute("CREATE SCHEMA uji")
        yield make_conninfo(SERVER, options="-csearch_path=uji")
        connection.execute("DROP SCHEMA uji CASCADE")


@pytest.fixture
def data(real_clean: CleanDatasets) -> IntegratedDatasets:
    return DataIntegrator().integrate(real_clean)


def fetch(database_url: str, query: str) -> list[tuple[object, ...]]:
    with psycopg.connect(database_url) as connection:
        return connection.execute(query.encode()).fetchall()


def test_loading_twice_does_not_duplicate_rows(database_url: str, data: IntegratedDatasets) -> None:
    loader = WarehouseLoader(database_url)
    loader.load(data)
    loader.load(data)

    assert fetch(database_url, "SELECT count(*) FROM dim_kelurahan") == [(40,)]
    assert fetch(database_url, "SELECT count(*) FROM fakta_fasilitas") == [(900,)]
    history = fetch(database_url, "SELECT jumlah_kelurahan, jumlah_fasilitas FROM riwayat_muat")
    assert history == [(40, 900), (40, 900)]


def test_failed_load_keeps_the_previous_data(database_url: str, data: IntegratedDatasets) -> None:
    loader = WarehouseLoader(database_url)
    loader.load(data)
    broken = replace(data, facilities=pd.concat([data.facilities, data.facilities.head(1)]))

    with pytest.raises(psycopg.errors.UniqueViolation):
        loader.load(broken)

    assert fetch(database_url, "SELECT count(*) FROM fakta_fasilitas") == [(900,)]
    assert fetch(database_url, "SELECT count(*) FROM riwayat_muat") == [(1,)]


def test_removed_facility_disappears_from_the_database(
    database_url: str, data: IntegratedDatasets
) -> None:
    loader = WarehouseLoader(database_url)
    loader.load(data)
    loader.load(replace(data, facilities=data.facilities.iloc[1:]))

    assert fetch(database_url, "SELECT count(*) FROM fakta_fasilitas") == [(899,)]


def test_empty_values_are_stored_as_null(database_url: str, data: IntegratedDatasets) -> None:
    WarehouseLoader(database_url).load(data)
    query = "SELECT count(*) - count(kapasitas), count(*) - count(latitude) FROM fakta_fasilitas"

    expected = data.facilities[["kapasitas", "latitude"]].isna().sum()
    assert fetch(database_url, query) == [tuple(expected.tolist())]


def test_sql_summary_matches_the_pandas_summary(
    database_url: str, data: IntegratedDatasets
) -> None:
    WarehouseLoader(database_url).load(data)
    rows = fetch(
        database_url,
        "SELECT kode_desa, total, aktif, aktif_per_10rb::float8 FROM ringkasan_kelurahan",
    )
    columns = ["total", "aktif", "aktif_per_10rb"]
    from_sql = pd.DataFrame(rows, columns=["kode_desa", *columns]).set_index("kode_desa")
    from_pandas = FacilityAnalyzer(data).village_summary()[columns]

    pd.testing.assert_frame_equal(
        from_sql.sort_index(), from_pandas.sort_index(), check_index_type=False
    )
