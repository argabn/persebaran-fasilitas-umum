"""Bentuk yang diharapkan dari setiap CSV mentah."""

from dataclasses import dataclass


@dataclass(frozen=True)
class DatasetSchema:
    """Nama file dan kolom wajib untuk satu dataset.

    Attributes:
        filename: Nama file CSV di folder data mentah.
        text_columns: Kolom yang dibaca sebagai teks, termasuk kode wilayah.
        numeric_columns: Kolom yang dibaca sebagai angka.
    """

    filename: str
    text_columns: tuple[str, ...]
    numeric_columns: tuple[str, ...]

    @property
    def columns(self) -> tuple[str, ...]:
        """Semua kolom wajib."""
        return self.text_columns + self.numeric_columns


REGION_SCHEMA = DatasetSchema(
    filename="master_wilayah_kelurahan.csv",
    text_columns=(
        "kode_desa",
        "kode_kecamatan",
        "kode_kelurahan",
        "nama_kota",
        "nama_kecamatan",
        "nama_kelurahan",
    ),
    numeric_columns=("jumlah_penduduk", "latitude_pusat", "longitude_pusat"),
)

POPULATION_SCHEMA = DatasetSchema(
    filename="data_kependudukan.csv",
    text_columns=("kode_desa",),
    numeric_columns=("jumlah_penduduk", "laki_laki", "perempuan", "luas_wilayah"),
)

FACILITY_SCHEMA = DatasetSchema(
    filename="data_lokasi_fasilitas_umum.csv",
    text_columns=(
        "id_lokasi",
        "kode_desa",
        "nama_lokasi",
        "jenis_lokasi",
        "alamat",
        "kepemilikan",
        "status_operasional",
    ),
    numeric_columns=("latitude", "longitude", "kapasitas"),
)
