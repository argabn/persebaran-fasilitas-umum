# Catatan tahap 2: pembersihan dan penggabungan data

Tahap ini menjawab soal 1 dan 2. Hasilnya 40 kelurahan dan 900 fasilitas, dan semua target kualitas data
terpenuhi. Mulai dari `notebooks/analisis_fasilitas_umum.ipynb`, lalu lihat kelasnya di `src/fasilitas_umum`.

## Alur kerja

| Kelas | Tugas |
| --- | --- |
| `DataLoader` | Membaca CSV |
| `DataCleaner` | Memperbaiki data dan mencatat perubahannya |
| `DataQualityChecker` | Memastikan hasilnya memenuhi target |
| `DataIntegrator` | Menggabungkan tabel lewat `kode_desa` |
| `DataPipeline` | Menjalankan semuanya berurutan dan menyimpan hasil |

## Keputusan yang diambil

**Dua puluh fasilitas berkode salah tidak dibuang.** Kodenya `35789999`, tetapi nama kelurahannya masih
tertulis di nama fasilitas. "Taman Bulak Banteng 1" pasti milik Bulak Banteng, dan nama itu hanya punya satu
kode. Kalau dibuang, beberapa kelurahan akan terlihat kekurangan fasilitas padahal tidak.

**Urutan langkahnya tidak bisa ditukar.** Nama kelurahan yang kosong di master diisi dulu dari nama
fasilitas. Setelah itu, master yang sudah lengkap dipakai untuk memulihkan kode fasilitas.

**Koordinat yang salah dikosongkan, bukan barisnya yang dihapus.** Fasilitasnya tetap ada dan tetap dihitung.
Ada 36 fasilitas tanpa koordinat lengkap, dan semuanya hanya tidak ikut di peta.

**Kapasitas kosong dibiarkan kosong.** Nilainya berkisar dari 2 sampai 499. Mengisinya dengan rata-rata akan
membuat data terlihat lengkap, padahal isinya tebakan.

**Nama yang sama tidak langsung dianggap duplikat.** Ada 287 fasilitas yang nama, jenis, dan kelurahannya
sama dengan fasilitas lain, tetapi ID-nya berbeda. Baris itu diberi tanda `nama_berulang`.

**Kode kecamatan tidak dipakai.** Setiap kecamatan punya empat kode berbeda, dan tidak ada bukti mana yang
benar. Pengelompokan memakai nama kecamatan.

## Istilah

- **Data yatim (orphan)**: baris yang kodenya tidak ada di tabel acuan.
- **Imputasi**: mengisi nilai kosong dengan perkiraan.
- **Relasi one-to-one dan many-to-one**: satu kelurahan punya satu data penduduk, sedangkan banyak fasilitas
  bisa berada di satu kelurahan.
- **Fixture**: data contoh yang disiapkan sekali dan dipakai banyak tes.

## Pertanyaan latihan

1. Mengapa duplikat harus dibuang sebelum data digabung?
2. Apa yang terjadi pada jumlah baris kalau `kode_desa` di data kependudukan tidak unik?
3. Kapan mengisi nilai kosong dengan median masuk akal, dan kapan tidak?
4. Bagaimana cara membuktikan bahwa 287 fasilitas tadi memang duplikat atau bukan?
