# Pipeline dan database

Versi 2.0 menambahkan database PostgreSQL, Docker, dan jadwal otomatis. Analisis dan jawaban soal 1 sampai 6
tidak berubah.

## Alur

```mermaid
flowchart LR
    A[(CSV mentah)] --> B[Bersihkan] --> C{Kualitas lolos?}
    C -- tidak --> X[Berhenti, database tidak berubah]
    C -- ya --> D[Gabungkan] --> E[(PostgreSQL)]
    D --> F[Tabel hasil dan grafik]
```

## Model tabel

```mermaid
erDiagram
    dim_kelurahan ||--o{ fakta_fasilitas : memiliki
    dim_kelurahan {
        text kode_desa PK
        text nama_kecamatan
        text nama_kelurahan
        integer jumlah_penduduk
        numeric luas_wilayah
    }
    fakta_fasilitas {
        text id_lokasi PK
        text kode_desa FK
        text jenis_lokasi
        text status_operasional
        integer kapasitas
    }
```

- `dim_kelurahan`: satu baris per kelurahan.
- `fakta_fasilitas`: satu baris per fasilitas.
- `ringkasan_kelurahan`: view yang menghitung rasio fasilitas aktif langsung dengan SQL.
- `riwayat_muat`: waktu dan jumlah baris setiap kali data dimuat.

Rancangan lengkapnya ada di `src/fasilitas_umum/sql/schema.sql`.

## Mencoba sendiri

Butuh Docker yang sedang berjalan.

```bash
make warehouse
```

```bash
docker compose exec db psql -U fasilitas -c "SELECT nama_kelurahan, jumlah_penduduk, aktif, round(aktif_per_10rb, 1) AS rasio FROM ringkasan_kelurahan ORDER BY aktif_per_10rb LIMIT 5"
```

```bash
make stop
```

`make stop` mematikan database tanpa menghapus isinya. Database lain juga bisa dipakai: isi `DATABASE_URL`, lalu
jalankan `make data`.

## Keputusan yang diambil

**Isi tabel diganti seluruhnya, bukan ditambah.** Datanya hanya 940 baris, jadi mengganti semuanya selesai dalam
sekejap. Program aman dijalankan berulang kali, dan fasilitas yang hilang dari CSV ikut hilang dari database.

**Semuanya terjadi dalam satu transaksi.** Kalau satu baris gagal, database kembali ke isi sebelumnya. Pembaca
tidak pernah melihat tabel yang setengah terisi.

**Aturan ditulis juga di database.** Pemeriksaan kualitas sudah ada di Python, tetapi tabel tetap punya kunci dan
batasan. Kalau suatu hari ada program lain yang mengisi tabel ini, aturannya tetap berlaku.

**Kode kecamatan tidak dimuat.** Kodenya tidak konsisten, seperti dijelaskan di catatan tahap 2.

**Hasil SQL dicocokkan dengan pandas.** Ada tes yang membandingkan rasio dari view dengan hasil
`FacilityAnalyzer` untuk semua kelurahan.

**Jadwalnya memakai GitHub Actions, bukan Airflow.** Pipeline ini hanya satu rangkaian langkah. Airflow berguna
kalau ada banyak pekerjaan yang saling bergantung, dan butuh server yang terus menyala. Jadwal di
`.github/workflows/pipeline.yml` berjalan setiap Senin pagi dan bisa juga dijalankan manual.

## Batasannya

- CSV sumbernya tidak berubah, jadi jadwal mingguan memastikan pipeline masih berjalan, bukan mengambil data baru.
- Database pada jadwal itu bersifat sementara dan hilang setelah selesai. Yang menyimpan data adalah database di
  komputer sendiri.
- Airflow, dbt, Spark, dan cloud sengaja tidak dipakai. Untuk 940 baris data statis, semuanya menambah kerumitan
  tanpa memberi manfaat.

## Istilah

- **Idempoten**: dijalankan sekali atau sepuluh kali, hasil akhirnya sama.
- **Transaksi**: kumpulan perintah yang berhasil semua atau dibatalkan semua.
- **Tabel dimensi dan tabel fakta**: dimensi menjelaskan "di mana" atau "apa", fakta mencatat hal yang dihitung.
- **COPY**: perintah PostgreSQL untuk memuat banyak baris sekaligus.

## Pertanyaan latihan

1. Kapan mengganti seluruh isi tabel tidak lagi masuk akal, dan apa gantinya?
2. Apa yang terjadi kalau `TRUNCATE` dan pemuatan data tidak berada dalam satu transaksi?
3. Mengapa view memakai `LEFT JOIN`, bukan `JOIN`?
4. Perubahan apa pada kebutuhan yang membuat Airflow layak dipakai?
