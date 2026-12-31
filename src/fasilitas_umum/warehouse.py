"""Memuat data bersih ke PostgreSQL."""

from importlib.resources import files

import pandas as pd
import psycopg
from psycopg import sql

from fasilitas_umum.integrator import IntegratedDatasets

VILLAGE_COLUMNS = (
    "kode_desa",
    "nama_kota",
    "nama_kecamatan",
    "nama_kelurahan",
    "jumlah_penduduk",
    "laki_laki",
    "perempuan",
    "luas_wilayah",
    "latitude_pusat",
    "longitude_pusat",
    "pusat_diperkirakan",
)
FACILITY_COLUMNS = (
    "id_lokasi",
    "kode_desa",
    "nama_lokasi",
    "jenis_lokasi",
    "alamat",
    "kepemilikan",
    "status_operasional",
    "kapasitas",
    "latitude",
    "longitude",
    "kode_dipulihkan",
    "nama_berulang",
)
WHOLE_NUMBERS = ("jumlah_penduduk", "laki_laki", "perempuan", "kapasitas")


class WarehouseLoader:
    """Mengganti isi database dengan data terbaru dalam satu transaksi.

    Kalau satu baris saja gagal, semuanya dibatalkan dan data lama tetap ada.
    Karena isinya diganti, bukan ditambah, program aman dijalankan berulang kali.
    """

    def __init__(self, database_url: str) -> None:
        """Simpan alamat database.

        Args:
            database_url: Alamat PostgreSQL, misalnya `postgresql://user@localhost/nama`.
        """
        self._database_url = database_url

    def load(self, data: IntegratedDatasets) -> None:
        """Siapkan tabel, ganti isinya, lalu catat riwayatnya.

        Raises:
            psycopg.Error: Database tidak bisa dihubungi, atau data melanggar aturan tabel.
        """
        schema = files("fasilitas_umum").joinpath("sql/schema.sql").read_bytes()
        with psycopg.connect(self._database_url) as connection:
            connection.execute(schema)
            connection.execute("TRUNCATE dim_kelurahan, fakta_fasilitas")
            # Kelurahan lebih dulu, karena setiap fasilitas merujuk ke kelurahannya.
            self._copy(connection, "dim_kelurahan", data.villages, VILLAGE_COLUMNS)
            self._copy(connection, "fakta_fasilitas", data.facilities, FACILITY_COLUMNS)
            connection.execute(
                "INSERT INTO riwayat_muat (jumlah_kelurahan, jumlah_fasilitas) VALUES (%s, %s)",
                (len(data.villages), len(data.facilities)),
            )

    @staticmethod
    def _copy(
        connection: psycopg.Connection, table: str, frame: pd.DataFrame, columns: tuple[str, ...]
    ) -> None:
        rows = frame[list(columns)]
        rows = rows.astype({name: "Int64" for name in WHOLE_NUMBERS if name in columns})
        # PostgreSQL mengenal None sebagai NULL, sedangkan NaN dianggap angka.
        rows = rows.astype(object).where(rows.notna(), None)
        statement = sql.SQL("COPY {} ({}) FROM STDIN").format(
            sql.Identifier(table), sql.SQL(", ").join(map(sql.Identifier, columns))
        )
        with connection.cursor() as cursor, cursor.copy(statement) as copy:
            for row in rows.itertuples(index=False, name=None):
                copy.write_row(row)
