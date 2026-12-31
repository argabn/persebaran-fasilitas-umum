"""Memeriksa apakah data hasil olahan memenuhi target kualitas."""

from dataclasses import dataclass

import pandas as pd

from fasilitas_umum.cleaner import LATITUDE_RANGE, LONGITUDE_RANGE, CleanDatasets
from fasilitas_umum.exceptions import DataQualityError


@dataclass(frozen=True)
class QualityCheck:
    """Satu pemeriksaan. Lulus kalau tidak ada baris yang melanggar."""

    dimensi: str
    pemeriksaan: str
    pelanggaran: int

    @property
    def lulus(self) -> bool:
        """Apakah target terpenuhi."""
        return self.pelanggaran == 0


class DataQualityChecker:
    """Menjalankan target kualitas data yang ditetapkan di rencana project."""

    def check(self, data: CleanDatasets) -> list[QualityCheck]:
        """Hitung jumlah pelanggaran untuk setiap target."""
        regions, population, facilities = data.regions, data.population, data.facilities
        unknown_code = ~facilities["kode_desa"].isin(regions["kode_desa"])
        empty_region = regions[["nama_kelurahan", "jumlah_penduduk"]].isna().any(axis=1)
        gender_total = population["laki_laki"] + population["perempuan"]
        official = regions["kode_desa"].map(population.set_index("kode_desa")["jumlah_penduduk"])
        return [
            QualityCheck("Konsistensi", "Kode fasilitas ada di master", int(unknown_code.sum())),
            QualityCheck(
                "Konsistensi", "ID fasilitas unik", int(facilities["id_lokasi"].duplicated().sum())
            ),
            QualityCheck(
                "Konsistensi", "Kode kelurahan unik", int(regions["kode_desa"].duplicated().sum())
            ),
            QualityCheck(
                "Konsistensi",
                "Laki-laki + perempuan = jumlah penduduk",
                int((gender_total != population["jumlah_penduduk"]).sum()),
            ),
            QualityCheck(
                "Konsistensi",
                "Jumlah penduduk sama di master dan kependudukan",
                int((regions["jumlah_penduduk"] != official).sum()),
            ),
            QualityCheck(
                "Kelengkapan", "Kelurahan punya nama dan penduduk", int(empty_region.sum())
            ),
            QualityCheck(
                "Akurasi",
                "Koordinat yang terisi berada di Surabaya",
                self._outside(facilities["latitude"], LATITUDE_RANGE)
                + self._outside(facilities["longitude"], LONGITUDE_RANGE),
            ),
        ]

    def ensure(self, data: CleanDatasets) -> None:
        """Hentikan program kalau ada target yang gagal.

        Raises:
            DataQualityError: Berisi daftar pemeriksaan yang gagal.
        """
        failed = [check for check in self.check(data) if not check.lulus]
        if failed:
            detail = "; ".join(f"{item.pemeriksaan} ({item.pelanggaran})" for item in failed)
            raise DataQualityError(f"Target kualitas data gagal: {detail}")

    @staticmethod
    def _outside(values: pd.Series, limits: tuple[float, float]) -> int:
        filled = values.dropna()
        return int((~filled.between(*limits)).sum())
