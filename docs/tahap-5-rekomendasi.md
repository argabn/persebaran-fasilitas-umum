# Catatan tahap 5: kesimpulan dan rekomendasi

Tahap ini menjawab soal 6. Mulai dari bagian 5 di `notebooks/analisis_fasilitas_umum.ipynb`, lalu lihat
`planner.py`. Hasilnya dirangkum di [ringkasan-hasil.md](ringkasan-hasil.md).

## Cara menghitung prioritas

Contohnya Tanah Kali Kedinding, dengan 9.887 penduduk dan 7 fasilitas aktif:

1. Seluruh wilayah punya 525 fasilitas aktif untuk 284.568 penduduk.
2. Bagian yang adil untuk 9.887 penduduk: 525 × 9.887 / 284.568 = 18,24, dibulatkan ke atas menjadi 19.
3. Kekurangannya 19 - 7 = 12.
4. Ada 6 fasilitas yang direnovasi, dan semuanya dipakai. Sisa kekurangan 6.
5. Ada 3 fasilitas yang tutup, dan semuanya dibuka kembali. Sisa kekurangan 3.
6. Tiga sisanya perlu dibangun baru.

## Keputusan yang diambil

**Urutannya memakai jumlah kekurangan, bukan rasio.** Rasio terendah belum tentu masalah terbesar. Banyu Urip
punya rasio terendah kedua, tetapi hanya kurang 7 fasilitas karena penduduknya 6.796. Gubeng kurang 13.

**Tidak memakai skor berbobot.** Skor seperti "50% rasio, 30% penduduk, 20% jenis" terlihat rapi, tetapi
bobotnya sulit dibela. "Kurang 12 fasilitas" bisa langsung dipahami dan dicek ulang.

**Targetnya rata-rata seluruh wilayah.** Data tidak menyertakan standar resmi. Kalau nanti ada, cukup bagian
target di `PriorityPlanner` yang diganti.

**Dikalikan dulu baru dibagi.** Komputer menyimpan pecahan dengan sedikit galat, jadi hasil yang seharusnya
tepat 7 bisa tersimpan sebagai 7,000000001 dan dibulatkan ke atas menjadi 8. Urutan ini mencegahnya, dan ada
tesnya.

## Istilah

- **Analisis kesenjangan (gap analysis)**: membandingkan kondisi sekarang dengan target.
- **Uji ketahanan (robustness check)**: memeriksa apakah rekomendasi berubah kalau asumsinya diganti.

## Pertanyaan latihan

1. Kalau semua kekurangan ditutup, apakah rasio seluruh wilayah tetap 18,4? Apa akibatnya untuk targetnya?
2. Mengapa Gubeng di urutan pertama, padahal rasionya terendah kelima?
3. Data tambahan apa yang paling kamu butuhkan sebelum memberikan rekomendasi ini ke pemerintah daerah?
4. Apa yang berubah kalau puskesmas dianggap lebih penting daripada taman?
