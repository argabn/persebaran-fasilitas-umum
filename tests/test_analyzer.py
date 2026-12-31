from dataclasses import replace

import pandas as pd
import pytest

from fasilitas_umum import CleanDatasets, DataIntegrator, FacilityAnalyzer, IntegratedDatasets


@pytest.fixture
def data() -> IntegratedDatasets:
    """Tiga kelurahan: satu besar, satu kecil, dan satu tanpa fasilitas."""
    villages = pd.DataFrame(
        {
            "kode_desa": ["01", "02", "03"],
            "nama_kecamatan": ["GUBENG", "GUBENG", "RUNGKUT"],
            "nama_kelurahan": ["MOJO", "AIRLANGGA", "WONOREJO"],
            "jumlah_penduduk": [9_000.0, 1_000.0, 5_000.0],
            "luas_wilayah": [3.0, 1.0, 2.0],
            "latitude_pusat": [-7.27, -7.28, -7.29],
            "longitude_pusat": [112.75, 112.76, 112.77],
        }
    )
    facilities = pd.DataFrame(
        {
            "kode_desa": ["01", "01", "01", "02"],
            "nama_kecamatan": ["GUBENG"] * 4,
            "nama_lokasi": ["Taman Mojo 1", "Taman Mojo 1", "Pasar Mojo 2", "Taman Airlangga 1"],
            "jenis_lokasi": ["TAMAN", "TAMAN", "PASAR", "TAMAN"],
            "status_operasional": ["AKTIF", "AKTIF", "TUTUP", "AKTIF"],
            "nama_berulang": [True, True, False, False],
        }
    )
    return IntegratedDatasets(villages=villages, facilities=facilities)


def test_ratio_counts_active_facilities_only(data: IntegratedDatasets) -> None:
    village = FacilityAnalyzer(data).village_summary().loc["01"]

    assert (village["total"], village["aktif"]) == (3, 2)
    assert village["aktif_per_10rb"] == pytest.approx(2 / 9_000 * 10_000)
    assert village["aktif_per_km2"] == pytest.approx(2 / 3)


def test_village_without_facilities_is_ranked_first(data: IntegratedDatasets) -> None:
    summary = FacilityAnalyzer(data).village_summary()

    assert summary.index.tolist() == ["03", "01", "02"]
    assert summary.loc["03", "aktif_per_10rb"] == 0


def test_type_that_is_only_closed_counts_as_missing(data: IntegratedDatasets) -> None:
    analyzer = FacilityAnalyzer(data)

    assert analyzer.active_by_type("kode_desa")["PASAR"].tolist() == [0, 0, 0]
    assert analyzer.village_summary()["jenis_tidak_ada"].to_dict() == {"03": 2, "01": 1, "02": 1}


def test_district_ratio_uses_totals_not_average_of_ratios(data: IntegratedDatasets) -> None:
    districts = FacilityAnalyzer(data).district_summary()

    # Rata-rata rasio kelurahannya 6,1. Total 3 fasilitas untuk 10.000 penduduk adalah 3.
    assert districts.loc["GUBENG", "aktif_per_10rb"] == pytest.approx(3)


def test_gini_is_zero_when_facilities_follow_population(data: IntegratedDatasets) -> None:
    fair = replace(data, villages=data.villages.assign(jumlah_penduduk=[2_000.0, 1_000.0, 1.0]))
    # Kelurahan ketiga tidak punya fasilitas, jadi dikeluarkan dari contoh ini.
    fair = replace(fair, villages=fair.villages.iloc[:2])

    assert FacilityAnalyzer(fair).gini() == pytest.approx(0)


def test_lorenz_curve_starts_at_zero_and_ends_at_one(data: IntegratedDatasets) -> None:
    curve = FacilityAnalyzer(data).lorenz_curve()

    assert curve.iloc[0].tolist() == [0, 0]
    assert curve.iloc[-1].tolist() == pytest.approx([1, 1])
    # Sepertiga penduduk tinggal di Wonorejo, yang tidak punya fasilitas aktif.
    assert curve.iloc[1].tolist() == pytest.approx([1 / 3, 0])


def test_repeated_names_are_counted_once_without_changing_the_original(
    data: IntegratedDatasets,
) -> None:
    analyzer = FacilityAnalyzer(data)

    assert len(analyzer.without_repeated_names().facilities) == 3
    assert len(analyzer.facilities) == 4


def test_real_data_totals_are_consistent(real_clean: CleanDatasets) -> None:
    analyzer = FacilityAnalyzer(DataIntegrator().integrate(real_clean))
    villages, districts = analyzer.village_summary(), analyzer.district_summary()

    assert (len(villages), len(districts)) == (40, 10)
    for summary in (villages, districts):
        assert summary["total"].sum() == 900
        assert summary["aktif"].sum() == 525
    assert analyzer.status_by_type().to_numpy().sum() == 900
