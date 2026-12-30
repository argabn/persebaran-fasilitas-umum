# Catatan tahap 1: persiapan lingkungan dan data

Tahap ini menyiapkan tempat kerja dan cara membaca data. Isi datanya belum diperbaiki sama sekali.

## Keputusan yang diambil

**Kode wilayah dibaca sebagai teks.** `35780001` terlihat seperti angka, tetapi tidak pernah dijumlahkan
atau dirata-rata. Kalau dibaca sebagai angka, kode `0012` akan berubah menjadi `12` dan tidak cocok lagi
saat digabung.

**`DataLoader` tidak membersihkan data.** Tugasnya hanya membaca dan memastikan kolomnya lengkap.
Pembersihan punya kelas sendiri di tahap 2. Dengan begitu, kalau ada angka yang aneh, kita tahu harus
memeriksa kelas yang mana.

**Program berhenti kalau kolomnya salah.** Data kosong masih wajar dan dibiarkan lewat. Kolom yang hilang
berarti filenya keliru, jadi lebih baik berhenti di awal dengan pesan yang jelas.

**Skema dipisah dari kelas pembaca.** Nama kolom ada di `schemas.py`. Kalau ada dataset baru, cukup
tambahkan skema tanpa mengubah `DataLoader`.

## Istilah

- **Skema**: daftar kolom yang harus ada beserta tipe datanya.
- **Dataclass**: kelas ringkas yang tugas utamanya menyimpan data.
- **CI (continuous integration)**: GitHub menjalankan tes sendiri setiap ada pull request.
- **Coverage**: persentase baris kode yang ikut dijalankan oleh tes.

## Pertanyaan latihan

1. Apa yang terjadi kalau `kode_desa` di satu tabel berupa teks, sedangkan di tabel lain berupa angka?
2. Mengapa `DataLoader` membiarkan 18 baris duplikat tetap ada?
3. Coverage sudah 100%. Apakah itu menjamin kodenya bebas dari kesalahan?
4. Mengapa tes memakai CSV kecil buatan sendiri, bukan hanya data asli?
