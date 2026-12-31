from dataclasses import replace

import pandas as pd
import pytest

from fasilitas_umum import (
    CleanDatasets,
    DataIntegrator,
    FacilityAnalyzer,
    IntegratedDatasets,
    StatisticalTester,
)


def make_data(population: list[float], active: list[int]) -> IntegratedDatasets:
    """Buat kelurahan dengan jumlah penduduk dan fasilitas aktif yang ditentukan."""
    codes = [f"{number:02}" for number in range(len(population))]
    villages = pd.DataFrame(
        {
            "kode_desa": codes,
            "nama_kecamatan": "GUBENG",
            "nama_kelurahan": codes,
            "jumlah_penduduk": population,
            "luas_wilayah": 1.0,
            "latitude_pusat": -7.27,
            "longitude_pusat": 112.75,
        }
    )
    facilities = pd.DataFrame(
        {"kode_desa": [c for c, n in zip(codes, active, strict=True) for _ in range(n)]}
    ).assign(nama_kecamatan="GUBENG", jenis_lokasi="TAMAN", status_operasional="AKTIF")
    return IntegratedDatasets(villages=villages, facilities=facilities)


@pytest.fixture(scope="module")
def real_data(real_clean: CleanDatasets) -> IntegratedDatasets:
    return DataIntegrator().integrate(real_clean)


def test_facilities_that_follow_population_fit_perfectly() -> None:
    data = make_data([1_000, 2_000, 3_000, 4_000], [10, 20, 30, 40])
    tester = StatisticalTester(FacilityAnalyzer(data))

    assert tester.population_fit().statistik == pytest.approx(0)
    assert not tester.population_fit().signifikan
    assert tester.population_correlation().efek == pytest.approx(1)
    assert tester.equal_share_fit().signifikan


def test_equal_facilities_do_not_fit_unequal_population() -> None:
    tester = StatisticalTester(FacilityAnalyzer(make_data([1_000, 9_000], [50, 50])))
    result = tester.population_fit()

    # Harapannya 10 dan 90, jadi statistiknya 40²/10 + 40²/90.
    assert result.statistik == pytest.approx(1600 / 10 + 1600 / 90)
    assert result.efek == pytest.approx((result.statistik / 100) ** 0.5)
    assert result.signifikan


def test_small_expected_counts_are_reported() -> None:
    result = StatisticalTester(FacilityAnalyzer(make_data([1_000, 1_000], [2, 2]))).population_fit()

    assert "tidak terpenuhi" in result.syarat


def test_strong_link_between_status_and_type_is_detected(real_data: IntegratedDatasets) -> None:
    status = real_data.facilities["jenis_lokasi"].map(
        lambda kind: "TUTUP" if kind == "TAMAN" else "AKTIF"
    )
    changed = replace(real_data, facilities=real_data.facilities.assign(status_operasional=status))
    result = StatisticalTester(FacilityAnalyzer(changed)).status_by_type()

    assert result.signifikan
    assert result.efek == pytest.approx(1)


def test_capacity_difference_is_detected(real_data: IntegratedDatasets) -> None:
    facilities = real_data.facilities
    capacity = facilities["kapasitas"] + facilities["jenis_lokasi"].eq("PASAR") * 1_000
    changed = replace(real_data, facilities=facilities.assign(kapasitas=capacity))

    assert StatisticalTester(FacilityAnalyzer(changed)).capacity_by_type().signifikan


def test_real_data_conclusions(real_data: IntegratedDatasets) -> None:
    tester = StatisticalTester(FacilityAnalyzer(real_data))
    results = tester.run_all()
    low, high = tester.correlation_interval()

    # Kesimpulan di notebook bergantung pada urutan ini.
    assert results["signifikan"].tolist() == [False, True, False, False, False]
    assert not results["syarat"].str.contains("tidak terpenuhi").any()
    assert low < 0 < high
    assert tester.normality()["p_value"].lt(0.05).tolist() == [False, True, True]
