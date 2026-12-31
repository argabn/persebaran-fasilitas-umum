-- Aman dijalankan berulang kali: tabel yang sudah ada tidak dibuat ulang.

CREATE TABLE IF NOT EXISTS dim_kelurahan (
    kode_desa          text PRIMARY KEY,
    nama_kota          text NOT NULL,
    nama_kecamatan     text NOT NULL,
    nama_kelurahan     text NOT NULL,
    jumlah_penduduk    integer NOT NULL CHECK (jumlah_penduduk > 0),
    laki_laki          integer NOT NULL,
    perempuan          integer NOT NULL,
    luas_wilayah       numeric NOT NULL CHECK (luas_wilayah > 0),
    latitude_pusat     double precision,
    longitude_pusat    double precision,
    pusat_diperkirakan boolean NOT NULL,
    CHECK (laki_laki + perempuan = jumlah_penduduk)
);

CREATE TABLE IF NOT EXISTS fakta_fasilitas (
    id_lokasi          text PRIMARY KEY,
    kode_desa          text NOT NULL REFERENCES dim_kelurahan,
    nama_lokasi        text NOT NULL,
    jenis_lokasi       text NOT NULL,
    alamat             text NOT NULL,
    kepemilikan        text NOT NULL,
    status_operasional text NOT NULL CHECK (status_operasional IN ('AKTIF', 'RENOVASI', 'TUTUP')),
    kapasitas          integer CHECK (kapasitas > 0),
    latitude           double precision,
    longitude          double precision,
    kode_dipulihkan    boolean NOT NULL,
    nama_berulang      boolean NOT NULL
);

CREATE INDEX IF NOT EXISTS fakta_fasilitas_kode_desa_idx ON fakta_fasilitas (kode_desa);

CREATE TABLE IF NOT EXISTS riwayat_muat (
    id               integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    waktu            timestamptz NOT NULL DEFAULT now(),
    jumlah_kelurahan integer NOT NULL,
    jumlah_fasilitas integer NOT NULL
);

CREATE OR REPLACE VIEW ringkasan_kelurahan AS
SELECT
    k.kode_desa,
    k.nama_kecamatan,
    k.nama_kelurahan,
    k.jumlah_penduduk,
    count(f.id_lokasi) AS total,
    count(f.id_lokasi) FILTER (WHERE f.status_operasional = 'AKTIF') AS aktif,
    count(f.id_lokasi) FILTER (WHERE f.status_operasional = 'AKTIF')
        * 10000.0 / k.jumlah_penduduk AS aktif_per_10rb
FROM dim_kelurahan AS k
-- LEFT JOIN, supaya kelurahan tanpa fasilitas tetap muncul dengan nilai nol.
LEFT JOIN fakta_fasilitas AS f USING (kode_desa)
GROUP BY k.kode_desa;
