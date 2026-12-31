# Ringkasan hasil

Semua angka dan gambar yang dibutuhkan untuk laporan dan slide ada di sini. Angkanya berasal dari notebook dan
bisa dibuat ulang dengan `make data`.

**Pertanyaan utama:** apakah fasilitas umum sudah merata, dan wilayah mana yang perlu didahulukan?

**Jawaban singkat:** belum merata, karena jumlah fasilitas tidak mengikuti jumlah penduduk. Lima kelurahan perlu
didahulukan, dan sebagian besar kekurangannya bisa ditutup tanpa membangun baru.

## Data dan pembersihan

| | Sebelum | Sesudah |
| --- | --- | --- |
| Baris wilayah | 44 | 40 |
| Baris fasilitas | 918 | 900 |
| Fasilitas dengan kode wilayah tidak dikenal | 20 | 0 |
| Kelurahan tanpa nama | 3 | 0 |
| Koordinat di luar batas bumi | 20 nilai | 0 |

Data fasilitas yang berkode salah tidak dibuang, karena nama kelurahannya masih terbaca dari nama fasilitas.
Rincian setiap perubahan ada di `data/processed/catatan_pembersihan.csv` setelah `make data` dijalankan.

## Temuan

| | Temuan | Angka | Gambar |
| --- | --- | --- | --- |
| 1 | Banyak fasilitas tidak bisa dipakai | 525 dari 900 aktif (58%), 203 direnovasi, 172 tutup | `01_status_per_jenis.png` |
| 2 | Rasio antar kelurahan sangat berbeda | 7,1 di Tanah Kali Kedinding, 99,7 di Bubutan, 18,4 seluruh wilayah | `02_peringkat_kelurahan.png` |
| 3 | Kecamatan Sawahan dan Wonokromo paling rendah | 14,0 dan 14,4 per 10.000 penduduk | `03_jenis_per_kecamatan.png` untuk rincian jenisnya |
| 4 | Fasilitas tidak mengikuti jumlah penduduk | rho 0,10 (p = 0,54), chi-square p < 0,001 | `04_penduduk_dan_fasilitas.png` |
| 5 | Pembagiannya timpang | 51% penduduk mendapat 31% fasilitas aktif, Gini 0,29 | `07_kurva_lorenz.png` |
| 6 | Jenis fasilitas tidak lengkap di 32 kelurahan | 65 jenis hilang, 46 di antaranya punya fasilitas sejenis yang tidak aktif | - |
| 7 | Status dan kapasitas tidak terbukti bergantung pada jenis | p = 0,53 dan p = 0,12 | `05_kapasitas_per_jenis.png` |

Gambar ada di `reports/figures`. Peta lokasinya ada di `06_peta_fasilitas.png`.

## Rekomendasi

1. **Dahulukan lima kelurahan.** Bersama-sama, kelimanya menanggung 59 dari 121 kekurangan (49%).

   | Kelurahan | Aktif | Target | Kurang | Selesaikan renovasi | Buka kembali | Bangun baru |
   | --- | --- | --- | --- | --- | --- | --- |
   | Gubeng | 14 | 27 | 13 | 5 | 2 | 6 |
   | Tanah Kali Kedinding | 7 | 19 | 12 | 6 | 3 | 3 |
   | Pacar Keling | 11 | 23 | 12 | 10 | 2 | 0 |
   | Ngagel Rejo | 15 | 27 | 12 | 5 | 7 | 0 |
   | Sidodadi | 10 | 20 | 10 | 7 | 3 | 0 |

2. **Aktifkan yang sudah ada sebelum membangun.** Renovasi (80) dan pembukaan kembali (28) menutup 89% kekurangan.
3. **Bangun baru hanya di tiga kelurahan:** Gubeng (6), Putat Jaya (4), dan Tanah Kali Kedinding (3).
4. **Pilih jenis yang belum tersedia.** Daftarnya ada di `reports/tables/jenis_tidak_tersedia.csv`.
5. **Pakai jumlah penduduk** saat merencanakan fasilitas berikutnya.

Gambar pendukungnya `08_prioritas_kelurahan.png`, dan daftar lengkap 21 kelurahan ada di
`reports/tables/prioritas_kelurahan.csv`.

## Keterbatasan

- Data sintetis, jadi hasilnya tidak menggambarkan Surabaya yang sebenarnya.
- Target 18,4 adalah rata-rata saat ini, bukan standar resmi.
- Semua jenis fasilitas dihitung setara, dan jarak tempuh warga tidak dihitung.
- Alasan sebuah fasilitas tutup tidak diketahui.
- Ada 287 fasilitas bernama sama tetapi ber-ID beda, dan semuanya tetap dihitung. Kalau setiap nama hanya dihitung
  sekali, lima kelurahan teratas dan hasil kelima uji tidak berubah.

## Pertanyaan yang mungkin muncul saat presentasi

**Mengapa memakai rasio, bukan jumlah?** Kelurahan dengan 14.000 penduduk butuh lebih banyak fasilitas daripada
yang hanya 2.000.

**Mengapa Gubeng didahulukan, padahal rasionya bukan yang terendah?** Penduduknya banyak, jadi jumlah fasilitas
yang kurang paling besar.

**Mengapa hanya fasilitas aktif yang dihitung?** Fasilitas yang tutup tidak melayani siapa pun. Kalau semuanya
dihitung, kondisinya terlihat lebih baik daripada kenyataannya.
