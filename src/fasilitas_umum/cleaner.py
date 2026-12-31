"""Membersihkan dataset mentah dan mencatat setiap perubahannya."""

from dataclasses import astuple, dataclass

import pandas as pd

from fasilitas_umum.loader import RawDatasets

UNKNOWN = "TIDAK DIKETAHUI"

# Batas kasar Kota Surabaya, sedikit dilebihkan supaya titik di tepi kota tidak terbuang.
LATITUDE_RANGE = (-7.5, -7.1)
LONGITUDE_RANGE = (112.5, 113.0)


@dataclass(frozen=True)
class CleaningRecord:
    """Satu tindakan pembersihan."""

    dataset: str
    kolom: str
    masalah: str
    jumlah_baris: int
    tindakan: str
    alasan: str


class CleaningLog:
    """Daftar tindakan pembersihan sesuai urutan kejadiannya."""

    COLUMNS = ("dataset", "kolom", "masalah", "jumlah_baris", "tindakan", "alasan")

    def __init__(self) -> None:
        """Mulai dengan catatan kosong."""
        self._records: list[CleaningRecord] = []

    def add(self, record: CleaningRecord) -> None:
        """Tambahkan satu catatan. Tindakan yang tidak mengenai baris apa pun dilewati."""
        if record.jumlah_baris > 0:
            self._records.append(record)

    def to_frame(self) -> pd.DataFrame:
        """Ubah catatan menjadi tabel."""
        return pd.DataFrame([astuple(record) for record in self._records], columns=self.COLUMNS)


@dataclass(frozen=True)
class CleanDatasets:
    """Tiga dataset bersih beserta catatan perubahannya."""

    regions: pd.DataFrame
    population: pd.DataFrame
    facilities: pd.DataFrame
    log: pd.DataFrame


class DataCleaner:
    """Membersihkan ketiga dataset dengan bukti dari dataset lain.

    Nilai diperbaiki hanya kalau ada buktinya di data. Kalau tidak ada, nilainya
    dibiarkan kosong atau diberi tanda. DataFrame mentah tidak pernah diubah.
    """

    def __init__(self, raw: RawDatasets) -> None:
        """Simpan data mentah yang akan dibersihkan.

        Args:
            raw: Hasil dari `DataLoader.load_all`.
        """
        self._raw = raw
        self._log = CleaningLog()

    def clean(self) -> CleanDatasets:
        """Jalankan semua langkah pembersihan.

        Urutannya penting. Nama kelurahan di fasilitas dipakai untuk mengisi master,
        lalu master yang sudah lengkap dipakai untuk memulihkan kode fasilitas.
        """
        self._log = CleaningLog()
        regions = self._drop_duplicates(self._raw.regions, "wilayah")
        population = self._drop_duplicates(self._raw.population, "kependudukan")
        facilities = self._drop_duplicates(self._raw.facilities, "fasilitas")

        regions = self._to_upper(regions, "nama_kecamatan", "wilayah")
        facilities = self._to_upper(facilities, "jenis_lokasi", "fasilitas")

        facility_village = self._village_from_name(facilities)
        regions = self._fill_village_names(regions, facilities["kode_desa"], facility_village)
        facilities = self._recover_village_codes(facilities, regions, facility_village)

        facilities = self._clear_invalid_coordinates(facilities)
        regions = self._fill_population(regions, population)
        regions = self._fill_centroids(regions, facilities)
        facilities = self._mark_remaining_gaps(facilities)

        return CleanDatasets(regions, population, facilities, self._log.to_frame())

    def _record(
        self, dataset: str, kolom: str, masalah: str, jumlah: int, tindakan: str, alasan: str
    ) -> None:
        self._log.add(CleaningRecord(dataset, kolom, masalah, jumlah, tindakan, alasan))

    def _drop_duplicates(self, frame: pd.DataFrame, dataset: str) -> pd.DataFrame:
        result = frame.drop_duplicates().reset_index(drop=True)
        self._record(
            dataset,
            "semua kolom",
            "baris sama persis",
            len(frame) - len(result),
            "dibuang, disisakan satu",
            "semua kolomnya sama",
        )
        return result

    def _to_upper(self, frame: pd.DataFrame, column: str, dataset: str) -> pd.DataFrame:
        cleaned = frame[column].str.strip().str.upper()
        self._record(
            dataset,
            column,
            "huruf besar dan kecil tercampur",
            int((cleaned != frame[column]).sum()),
            "diseragamkan ke huruf besar",
            "hanya cara penulisannya yang berbeda",
        )
        return frame.assign(**{column: cleaned})

    @staticmethod
    def _village_from_name(facilities: pd.DataFrame) -> pd.Series:
        """Ambil nama kelurahan dari nama fasilitas.

        Pola namanya selalu "<jenis> <kelurahan> <nomor>", misalnya
        "Tempat Ibadah Sawahan 7" menghasilkan "SAWAHAN".
        """
        pairs = zip(facilities["nama_lokasi"], facilities["jenis_lokasi"], strict=True)
        villages = [
            name.upper().removeprefix(f"{kind} ").rsplit(" ", 1)[0] if pd.notna(name) else pd.NA
            for name, kind in pairs
        ]
        return pd.Series(villages, index=facilities.index, dtype="string")

    def _fill_village_names(
        self, regions: pd.DataFrame, facility_codes: pd.Series, facility_village: pd.Series
    ) -> pd.DataFrame:
        names_per_code = facility_village.groupby(facility_codes).agg(["nunique", "first"])
        # Nama dipakai hanya kalau semua fasilitas di kode itu menyebut kelurahan yang sama.
        certain = names_per_code.loc[names_per_code["nunique"] == 1, "first"]
        filled = regions["nama_kelurahan"].fillna(regions["kode_desa"].map(certain))
        self._record(
            "wilayah",
            "nama_kelurahan",
            "kosong",
            int((regions["nama_kelurahan"].isna() & filled.notna()).sum()),
            "diisi dari nama fasilitas",
            "semua fasilitas di kelurahan itu menyebut nama yang sama",
        )
        return regions.assign(nama_kelurahan=filled)

    def _recover_village_codes(
        self, facilities: pd.DataFrame, regions: pd.DataFrame, facility_village: pd.Series
    ) -> pd.DataFrame:
        # Nama yang dipakai lebih dari satu kelurahan tidak bisa menunjuk satu kode.
        unique_names = regions.dropna(subset=["nama_kelurahan"]).drop_duplicates(
            "nama_kelurahan", keep=False
        )
        code_by_name = unique_names.set_index("nama_kelurahan")["kode_desa"]
        orphan = ~facilities["kode_desa"].isin(regions["kode_desa"])
        found = facility_village.map(code_by_name).where(orphan)
        self._record(
            "fasilitas",
            "kode_desa",
            "tidak ada di master wilayah",
            int(found.notna().sum()),
            "dipulihkan dari nama fasilitas",
            "nama kelurahannya cocok dengan tepat satu kode",
        )
        return facilities.assign(
            kode_desa=found.fillna(facilities["kode_desa"]), kode_dipulihkan=found.notna()
        )

    def _clear_invalid_coordinates(self, facilities: pd.DataFrame) -> pd.DataFrame:
        result = facilities.copy()
        for column, (low, high) in (
            ("latitude", LATITUDE_RANGE),
            ("longitude", LONGITUDE_RANGE),
        ):
            self._record(
                "fasilitas",
                column,
                "kosong",
                int(result[column].isna().sum()),
                "dibiarkan kosong",
                "mengisi titik berarti mengarang lokasi",
            )
            outside = result[column].notna() & ~result[column].between(low, high)
            result[column] = result[column].mask(outside)
            self._record(
                "fasilitas",
                column,
                "di luar wilayah Surabaya",
                int(outside.sum()),
                "dikosongkan",
                "titiknya tidak mungkin benar, tetapi fasilitasnya tetap dihitung",
            )
        result["koordinat_valid"] = result[["latitude", "longitude"]].notna().all(axis=1)
        return result

    def _fill_population(self, regions: pd.DataFrame, population: pd.DataFrame) -> pd.DataFrame:
        official = regions["kode_desa"].map(population.set_index("kode_desa")["jumlah_penduduk"])
        filled = regions["jumlah_penduduk"].fillna(official)
        self._record(
            "wilayah",
            "jumlah_penduduk",
            "kosong",
            int((regions["jumlah_penduduk"].isna() & filled.notna()).sum()),
            "diisi dari data kependudukan",
            "nilai lain di kedua data sama persis",
        )
        return regions.assign(jumlah_penduduk=filled)

    def _fill_centroids(self, regions: pd.DataFrame, facilities: pd.DataFrame) -> pd.DataFrame:
        result = regions.copy()
        estimated = pd.Series(False, index=regions.index)
        for center, point in (("latitude_pusat", "latitude"), ("longitude_pusat", "longitude")):
            median = regions["kode_desa"].map(facilities.groupby("kode_desa")[point].median())
            filled = regions[center].isna() & median.notna()
            result[center] = regions[center].fillna(median)
            estimated |= filled
            self._record(
                "wilayah",
                center,
                "kosong",
                int(filled.sum()),
                "diperkirakan dari median titik fasilitas",
                "hanya dipakai untuk label peta, dan diberi tanda",
            )
        return result.assign(pusat_diperkirakan=estimated)

    def _mark_remaining_gaps(self, facilities: pd.DataFrame) -> pd.DataFrame:
        result = facilities.copy()
        # Dihitung sebelum nama kosong diisi, supaya yang tidak bernama tidak dianggap kembar.
        same_name = result["nama_lokasi"].notna() & result.duplicated(
            ["nama_lokasi", "jenis_lokasi", "kode_desa"], keep=False
        )
        result["nama_berulang"] = same_name
        self._record(
            "fasilitas",
            "nama_lokasi",
            "nama, jenis, dan kelurahan sama tetapi ID berbeda",
            int(same_name.sum()),
            "dipertahankan dan diberi tanda",
            "ID-nya berbeda, jadi belum tentu duplikat",
        )
        for column in ("nama_lokasi", "alamat"):
            self._record(
                "fasilitas",
                column,
                "kosong",
                int(result[column].isna().sum()),
                f"diisi '{UNKNOWN}'",
                "tidak dipakai dalam perhitungan",
            )
            result[column] = result[column].fillna(UNKNOWN)
        self._record(
            "fasilitas",
            "kapasitas",
            "kosong",
            int(result["kapasitas"].isna().sum()),
            "dibiarkan kosong",
            "kapasitas sangat beragam, jadi tebakan akan menyesatkan",
        )
        return result
