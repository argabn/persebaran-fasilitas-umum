# Analisis Persebaran Fasilitas Umum Berdasarkan Wilayah Administratif

Pipeline yang membersihkan data fasilitas umum, memeriksa kualitasnya, memuatnya ke PostgreSQL, lalu
menghasilkan analisis dan daftar kelurahan prioritas.

Dibuat dengan Python, pandas, PostgreSQL, Docker, dan GitHub Actions.

## Hasil

- Hanya 525 dari 900 fasilitas (58%) yang aktif.
- Fasilitas tidak dibagi menurut jumlah penduduk. Rata-rata ada 13 fasilitas aktif per kelurahan, dan
  jumlahnya tidak terbukti bertambah di kelurahan yang penduduknya lebih banyak.
- 21 dari 40 kelurahan, tempat tinggal 69% penduduk, berada di bawah rasio seluruh wilayah.
- Kekurangannya 121 fasilitas aktif. Sebanyak 108 bisa ditutup dengan menyelesaikan renovasi dan membuka
  kembali yang tutup, jadi hanya 13 yang perlu dibangun baru.

![Kekurangan fasilitas di sepuluh kelurahan prioritas](reports/figures/08_prioritas_kelurahan.png)

Temuan, rekomendasi, dan keterbatasan lengkapnya ada di [docs/ringkasan-hasil.md](docs/ringkasan-hasil.md).

## Melihat hasil

Semua hasil di bawah bisa dibuka tanpa memasang apa pun.

| Yang dicari | File |
| --- | --- |
| Analisis lengkap beserta kode, tabel, dan grafik | [Notebook](notebooks/analisis_fasilitas_umum.ipynb), sudah dijalankan |
| Laporan 18 halaman | [PDF](reports/laporan-persebaran-fasilitas-umum.pdf) atau [Word](reports/laporan-persebaran-fasilitas-umum.docx) |
| Presentasi 15 slide | [PDF](reports/presentasi-persebaran-fasilitas-umum.pdf) atau [PowerPoint](reports/presentasi-persebaran-fasilitas-umum.pptx) |
| Tabel dan grafik | [reports/tables](reports/tables) dan [reports/figures](reports/figures) |

## Menjalankan project

### 1. Siapkan alat

Pasang [uv](https://docs.astral.sh/uv/getting-started/installation/). Python 3.11 dan semua library akan dipasang oleh uv
dengan versi yang dikunci di `uv.lock`. `make` biasanya sudah ada di macOS dan Linux. Di Windows, pakai kolom
"Tanpa make" pada tabel langkah 3.

### 2. Ambil project

```bash
git clone https://github.com/argabn/persebaran-fasilitas-umum.git
cd persebaran-fasilitas-umum
```

Kalau memakai file zip, ekstrak dulu, lalu buka terminal di folder `persebaran-fasilitas-umum`.

### 3. Jalankan

Mulai dari `make setup`. Perintah lainnya bisa dipakai sesuai kebutuhan.

| Perintah | Tanpa make | Kegunaan |
| --- | --- | --- |
| `make setup` | `uv sync --locked` | Memasang library di `.venv` |
| `make data` | `uv run python -m fasilitas_umum` | Mengolah CSV mentah, lalu menyimpan data bersih, tabel, dan grafik |
| `make notebook` | `uv run jupyter nbconvert --to notebook --execute --inplace notebooks/analisis_fasilitas_umum.ipynb` | Menjalankan ulang notebook dari awal |
| `make check` | `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy`, `uv run pytest` | Memeriksa gaya kode, tipe data, dan menjalankan tes |

Untuk membuka notebook dan mencoba kodenya sendiri:

```bash
uv run jupyter lab notebooks/analisis_fasilitas_umum.ipynb
```

### 4. Muat ke PostgreSQL (opsional)

Langkah ini hanya butuh [Docker](https://docs.docker.com/get-started/get-docker/) yang sedang berjalan, tanpa `make setup`.

```bash
make warehouse
```

Tanpa make, jalankan `docker compose up -d --wait db`, lalu `docker compose run --rm --build pipeline`.
Hentikan database dengan `make stop` atau `docker compose down`. Cara melihat isinya ada di
[docs/pipeline-dan-database.md](docs/pipeline-dan-database.md). Tes database di `make check` dilewati kalau
`TEST_DATABASE_URL` kosong.

## Struktur folder

| Folder | Isi |
| --- | --- |
| `data/raw` | CSV asli, tidak pernah diubah |
| `data/processed` | Hasil olahan, bisa dibuat ulang |
| `src/fasilitas_umum` | Kelas Python untuk pipeline dan notebook, serta rancangan tabel di `sql/` |
| `tests` | Tes otomatis |
| `notebooks` | Notebook analisis |
| `reports/figures` | Grafik untuk laporan dan slide |
| `reports/tables` | Tabel hasil analisis |
| `reports/laporan-persebaran-fasilitas-umum.*`, `reports/presentasi-persebaran-fasilitas-umum.*` | Laporan 18 halaman dan presentasi 15 slide |
| `docs` | Ringkasan hasil, penjelasan pipeline, dan catatan belajar tiap tahap |

## Alur program

```mermaid
flowchart LR
    CSV[(CSV mentah)] --> DataLoader --> DataCleaner --> DataQualityChecker --> DataIntegrator
    DataIntegrator --> WarehouseLoader --> DB[(PostgreSQL)]
    DataIntegrator --> FacilityAnalyzer
    FacilityAnalyzer --> StatisticalTester
    FacilityAnalyzer --> PriorityPlanner
    FacilityAnalyzer --> FacilityVisualizer
    PriorityPlanner --> FacilityVisualizer
```

`DataPipeline` menjalankan bagian dari `DataLoader` sampai `DataIntegrator`. Kalau target kualitas data tidak
terpenuhi, `DataQualityChecker` menghentikan program sebelum data digabung.

## Data

Data bersifat sintetis untuk latihan. Kode wilayah dan koordinatnya bukan referensi resmi.

| File | Baris | Isi |
| --- | --- | --- |
| `master_wilayah_kelurahan.csv` | 44 | Kelurahan dan kecamatan |
| `data_kependudukan.csv` | 40 | Jumlah penduduk dan luas wilayah |
| `data_lokasi_fasilitas_umum.csv` | 918 | Lokasi, jenis, status, dan kapasitas fasilitas |

## Alur branch

| Branch | Kegunaan | Dibuat dari | Digabung ke |
| --- | --- | --- | --- |
| `main` | Versi stabil | - | - |
| `develop` | Integrasi pekerjaan yang sedang berjalan | `main` | `main` |
| `feature/<nama>` | Fitur baru | `develop` | `develop` |
| `fix/<nama>` | Perbaikan bug | `develop` | `develop` |
| `docs/<nama>` | Dokumentasi | `develop` | `develop` |
| `hotfix/<nama>` | Perbaikan mendesak pada versi stabil | `main` | `main` dan `develop` |

Perubahan masuk ke `main` dan `develop` melalui pull request. Pesan commit mengikuti
[Conventional Commits](https://www.conventionalcommits.org/), misalnya `feat:`, `fix:`, dan `docs:`.
