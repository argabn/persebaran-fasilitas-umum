"""Membaca CSV mentah tanpa mengubah isinya."""

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from fasilitas_umum.exceptions import DatasetNotFoundError, SchemaMismatchError
from fasilitas_umum.schemas import (
    FACILITY_SCHEMA,
    POPULATION_SCHEMA,
    REGION_SCHEMA,
    DatasetSchema,
)


@dataclass(frozen=True)
class RawDatasets:
    """Tiga dataset mentah yang selalu dipakai bersama."""

    regions: pd.DataFrame
    population: pd.DataFrame
    facilities: pd.DataFrame


class DataLoader:
    """Membaca dataset mentah dan memastikan bentuknya sesuai skema.

    Kelas ini sengaja tidak memperbaiki data. Data kosong, duplikat, dan kode
    yang salah tetap dibiarkan supaya kondisi aslinya bisa diperiksa.
    """

    def __init__(self, raw_dir: Path) -> None:
        """Simpan lokasi folder data mentah.

        Args:
            raw_dir: Folder yang berisi ketiga file CSV.
        """
        self._raw_dir = raw_dir

    def load_all(self) -> RawDatasets:
        """Baca ketiga dataset sekaligus."""
        return RawDatasets(
            regions=self.load(REGION_SCHEMA),
            population=self.load(POPULATION_SCHEMA),
            facilities=self.load(FACILITY_SCHEMA),
        )

    def load(self, schema: DatasetSchema) -> pd.DataFrame:
        """Baca satu dataset.

        Args:
            schema: Nama file, kolom wajib, dan tipe datanya.

        Returns:
            Isi CSV dengan urutan kolom mengikuti skema.

        Raises:
            DatasetNotFoundError: File tidak ditemukan.
            SchemaMismatchError: Ada kolom yang hilang, atau kolom angka berisi teks.
        """
        path = self._raw_dir / schema.filename
        if not path.is_file():
            raise DatasetNotFoundError(f"File tidak ditemukan: {path}")

        # Semua kolom dibaca sebagai teks dulu. Kalau kode wilayah dibaca sebagai
        # angka, nol di depannya akan hilang dan penggabungan data bisa gagal.
        frame = pd.read_csv(path, dtype="string", encoding="utf-8-sig")

        missing = [column for column in schema.columns if column not in frame.columns]
        if missing:
            raise SchemaMismatchError(f"{schema.filename}: kolom hilang {missing}")

        frame = frame[list(schema.columns)]
        for column in schema.numeric_columns:
            try:
                frame[column] = pd.to_numeric(frame[column]).astype("float64")
            except ValueError as error:
                raise SchemaMismatchError(
                    f"{schema.filename}: kolom '{column}' berisi nilai yang bukan angka"
                ) from error
        return frame
