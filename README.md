# Analisis Persebaran Fasilitas Umum Berdasarkan Wilayah Administratif

Studi kasus data engineering tentang persebaran fasilitas umum menurut wilayah administratif.

> Status: persiapan. Ruang lingkup, sumber data, dan rancangan teknis belum ditetapkan.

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
