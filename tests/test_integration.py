from dataclasses import replace
from pathlib import Path

import pandas as pd
import pytest

from fasilitas_umum import CleanDatasets, DataIntegrator, DataPipeline, DataQualityChecker
from fasilitas_umum.exceptions import DataQualityError, IntegrationError

RAW_DIR = Path(__file__).parents[1] / "data" / "raw"


def test_integration_keeps_every_row(clean: CleanDatasets) -> None:
    result = DataIntegrator().integrate(clean)

    assert len(result.villages) == 2
    assert len(result.facilities) == 5
    assert result.facilities["jumlah_penduduk"].notna().all()


def test_unmatched_code_stops_integration(clean: CleanDatasets) -> None:
    facilities = clean.facilities.assign(kode_desa="99")

    with pytest.raises(IntegrationError, match="99"):
        DataIntegrator().integrate(replace(clean, facilities=facilities))


def test_duplicate_code_stops_integration(clean: CleanDatasets) -> None:
    population = pd.concat([clean.population, clean.population])

    with pytest.raises(IntegrationError, match="tidak unik"):
        DataIntegrator().integrate(replace(clean, population=population))


def test_quality_failure_names_the_problem(clean: CleanDatasets) -> None:
    DataQualityChecker().ensure(clean)
    broken = clean.facilities.assign(latitude=99.0, id_lokasi="A")

    with pytest.raises(DataQualityError, match=r"ID fasilitas unik \(4\).*Koordinat"):
        DataQualityChecker().ensure(replace(clean, facilities=broken))


def test_pipeline_output_passes_quality_and_keeps_codes_as_text(
    tmp_path: Path, real_clean: CleanDatasets
) -> None:
    assert all(check.lulus for check in DataQualityChecker().check(real_clean))

    result = DataPipeline(RAW_DIR, tmp_path).run()

    saved = pd.read_csv(tmp_path / "fasilitas.csv", dtype={"kode_desa": "string"})
    assert len(result.villages) == 40
    assert len(saved) == 900
    assert set(saved["kode_desa"]) == set(result.villages["kode_desa"])
