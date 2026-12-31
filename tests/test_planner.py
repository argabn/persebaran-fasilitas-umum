import pandas as pd
import pytest

from fasilitas_umum import (
    CleanDatasets,
    DataIntegrator,
    FacilityAnalyzer,
    IntegratedDatasets,
    PriorityPlanner,
)


def make_planner(statuses: dict[str, list[str]], population: list[float]) -> PriorityPlanner:
    """Buat satu kelurahan untuk setiap kunci, dengan status fasilitasnya."""
    villages = pd.DataFrame(
        {
            "kode_desa": list(statuses),
            "nama_kecamatan": "GUBENG",
            "nama_kelurahan": [f"KELURAHAN {code}" for code in statuses],
            "jumlah_penduduk": population,
            "luas_wilayah": 1.0,
            "latitude_pusat": -7.27,
            "longitude_pusat": 112.75,
        }
    )
    rows = [(code, status) for code, items in statuses.items() for status in items]
    facilities = pd.DataFrame(rows, columns=["kode_desa", "status_operasional"]).assign(
        nama_kecamatan="GUBENG", jenis_lokasi="TAMAN"
    )
    return PriorityPlanner(FacilityAnalyzer(IntegratedDatasets(villages, facilities)))


def test_gap_is_closed_with_the_lightest_step_first() -> None:
    planner = make_planner(
        {"01": ["RENOVASI", "TUTUP", "TUTUP"], "02": ["AKTIF"] * 10}, [1_000, 1_000]
    )
    plan = planner.priorities()

    assert plan.index.tolist() == ["01"]
    steps = ["target", "kekurangan", "selesaikan_renovasi", "buka_kembali", "bangun_baru"]
    assert plan[steps].to_numpy().tolist() == [[5, 5, 1, 2, 2]]


def test_only_as_many_facilities_as_needed_are_reactivated() -> None:
    planner = make_planner({"01": ["RENOVASI"] * 9, "02": ["AKTIF"] * 4}, [1_000, 1_000])

    assert planner.priorities().loc["01", "selesaikan_renovasi"] == 2


def test_no_priority_when_facilities_follow_population() -> None:
    planner = make_planner(
        {"01": ["AKTIF"] * 3, "02": ["AKTIF"] * 7, "03": ["AKTIF"] * 11}, [300, 700, 1_100]
    )

    assert planner.priorities().empty


def test_missing_type_shows_whether_it_can_be_reactivated() -> None:
    planner = make_planner({"01": ["TUTUP", "RENOVASI"], "02": ["AKTIF"], "03": []}, [1, 1, 1])
    missing = planner.missing_types()

    assert missing[["kode_desa", "tidak_aktif"]].to_numpy().tolist() == [["01", 2], ["03", 0]]


@pytest.fixture(scope="module")
def analyzer(real_clean: CleanDatasets) -> FacilityAnalyzer:
    return FacilityAnalyzer(DataIntegrator().integrate(real_clean))


def test_real_plan_adds_up(analyzer: FacilityAnalyzer) -> None:
    plan = PriorityPlanner(analyzer).priorities()
    steps = plan[["selesaikan_renovasi", "buka_kembali", "bangun_baru"]]

    assert len(plan) == 21
    assert steps.sum().tolist() == [80, 28, 13]
    assert steps.sum(axis=1).tolist() == plan["kekurangan"].tolist()
    assert (plan["aktif_per_10rb"] < analyzer.city_ratio()).all()


def test_missing_types_match_the_village_summary(analyzer: FacilityAnalyzer) -> None:
    missing = PriorityPlanner(analyzer).missing_types()

    assert len(missing) == analyzer.village_summary()["jenis_tidak_ada"].sum()


def test_top_five_do_not_depend_on_repeated_names(analyzer: FacilityAnalyzer) -> None:
    # Rekomendasi pertama di notebook menyebut kelima kelurahan ini.
    top = PriorityPlanner(analyzer).priorities().head(5)
    strict = PriorityPlanner(analyzer.without_repeated_names()).priorities().head(5)

    assert set(top.index) == set(strict.index)
