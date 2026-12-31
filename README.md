# Analisis Persebaran Fasilitas Umum Berdasarkan Wilayah Administratif

Studi kasus data engineering tentang persebaran fasilitas umum menurut wilayah administratif.

> Status: tahap 4 dari 6, analisis statistik. Rekomendasi belum dikerjakan.

## Menjalankan project

Butuh [uv](https://docs.astral.sh/uv/) dan `make`. Versi semua library dikunci di `uv.lock`.

```bash
make setup
```

```bash
make data
```

```bash
make notebook
```

```bash
make check
```

`make setup` memasang library di `.venv`. `make data` mengolah CSV mentah, lalu menyimpan
hasilnya di `data/processed`, tabel hasil uji di `reports/tables`, dan grafiknya di `reports/figures`. `make notebook` menjalankan ulang notebook dari awal. `make check` memeriksa gaya kode, tipe data, dan menjalankan tes.

## Struktur folder

| Folder | Isi |
| --- | --- |
| `data/raw` | CSV asli, tidak pernah diubah |
| `data/processed` | Hasil olahan, bisa dibuat ulang |
| `src/fasilitas_umum` | Kelas Python yang dipakai notebook |
| `tests` | Tes otomatis |
| `notebooks` | Notebook analisis |
| `reports/figures` | Grafik untuk laporan dan slide |
| `reports/tables` | Tabel hasil analisis |
| `docs` | Catatan belajar tiap tahap |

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
