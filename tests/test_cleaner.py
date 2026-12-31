import pandas as pd

from fasilitas_umum import CleanDatasets, DataCleaner, RawDatasets
from fasilitas_umum.cleaner import UNKNOWN


def by_id(data: CleanDatasets) -> pd.DataFrame:
    return data.facilities.set_index("id_lokasi")


def test_exact_duplicates_are_removed_once(clean: CleanDatasets) -> None:
    assert clean.regions["kode_desa"].tolist() == ["01", "02"]
    assert clean.facilities["id_lokasi"].tolist() == ["A", "B", "C", "D", "E"]


def test_letter_case_is_uniform(clean: CleanDatasets) -> None:
    assert clean.regions["nama_kecamatan"].unique().tolist() == ["GUBENG"]
    assert by_id(clean).loc["A", "jenis_lokasi"] == "PASAR"


def test_village_name_comes_from_its_facilities(clean: CleanDatasets) -> None:
    assert clean.regions["nama_kelurahan"].tolist() == ["MOJO", "AIRLANGGA"]


def test_conflicting_names_are_not_used(raw: RawDatasets) -> None:
    raw.facilities.loc[1, "nama_lokasi"] = "Tempat Ibadah Mojo 2"

    regions = DataCleaner(raw).clean().regions

    assert regions["nama_kelurahan"].isna().tolist() == [False, True]


def test_unknown_code_is_recovered_and_flagged(clean: CleanDatasets) -> None:
    facilities = by_id(clean)

    assert facilities.loc["C", "kode_desa"] == "02"
    assert facilities.index[facilities["kode_dipulihkan"]].tolist() == ["C"]


def test_code_stays_when_name_gives_no_evidence(raw: RawDatasets) -> None:
    raw.facilities.loc[2, "nama_lokasi"] = None

    assert by_id(DataCleaner(raw).clean()).loc["C", "kode_desa"] == "99"


def test_impossible_coordinates_are_emptied_but_rows_stay(clean: CleanDatasets) -> None:
    facilities = by_id(clean)

    assert pd.isna(facilities.loc["A", "latitude"])
    assert pd.isna(facilities.loc["B", "longitude"])
    assert facilities.index[facilities["koordinat_valid"]].tolist() == ["C", "E"]


def test_population_and_centroid_are_filled(clean: CleanDatasets) -> None:
    second = clean.regions.set_index("kode_desa").loc["02"]

    assert second["jumlah_penduduk"] == 200
    # Median dari B, C, D, dan E: -7.30, -7.28, -7.26, -7.24.
    assert round(second["latitude_pusat"], 4) == -7.27
    assert second["pusat_diperkirakan"]


def test_unknown_capacity_is_not_guessed(clean: CleanDatasets) -> None:
    assert pd.isna(by_id(clean).loc["C", "kapasitas"])


def test_repeated_names_are_flagged_and_empty_names_are_not(clean: CleanDatasets) -> None:
    facilities = by_id(clean)

    assert facilities.index[facilities["nama_berulang"]].tolist() == ["B", "E"]
    assert facilities.loc["D", "nama_lokasi"] == UNKNOWN


def test_raw_data_is_untouched_and_log_does_not_accumulate(raw: RawDatasets) -> None:
    before = raw.facilities.copy(deep=True)
    cleaner = DataCleaner(raw)

    first, second = cleaner.clean(), cleaner.clean()

    pd.testing.assert_frame_equal(raw.facilities, before)
    pd.testing.assert_frame_equal(first.log, second.log)


def test_real_data_changes_match_the_inspection(real_clean: CleanDatasets) -> None:
    log = real_clean.log.set_index(["dataset", "kolom", "masalah"])["jumlah_baris"]

    assert log["wilayah", "semua kolom", "baris sama persis"] == 4
    assert log["fasilitas", "semua kolom", "baris sama persis"] == 18
    assert log["fasilitas", "kode_desa", "tidak ada di master wilayah"] == 20
    assert log["wilayah", "nama_kelurahan", "kosong"] == 3
    assert len(real_clean.regions) == 40
    assert len(real_clean.facilities) == 900
