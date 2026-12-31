# Catatan tahap 3: eksplorasi dan visualisasi

Tahap ini menjawab soal 3 dan menyiapkan grafik untuk soal 5. Mulai dari bagian 3 di
`notebooks/analisis_fasilitas_umum.ipynb`, lalu lihat `analyzer.py` dan `visualizer.py`.

## Yang ditemukan

- Hanya 525 dari 900 fasilitas (58%) yang aktif.
- Seluruh wilayah punya 18,4 fasilitas aktif per 10.000 penduduk. Kelurahan terendah, Tanah Kali
  Kedinding, hanya 7,1. Yang tertinggi, Bubutan, mencapai 99,7.
- Kelurahan berpenduduk banyak tidak terlihat punya lebih banyak fasilitas aktif.
- 32 dari 40 kelurahan tidak punya fasilitas aktif untuk setidaknya satu jenis. Taman paling sering tidak
  ada, yaitu di 12 kelurahan.

Semua ini baru pengamatan. Apakah polanya nyata atau kebetulan diuji di tahap 4.

## Alur kerja

| Kelas | Tugas |
| --- | --- |
| `FacilityAnalyzer` | Menghitung jumlah dan rasio per wilayah dan jenis |
| `FacilityVisualizer` | Mengubah hasil hitungan menjadi grafik |

`make data` sekarang juga menyimpan enam grafik di `reports/figures`.

## Keputusan yang diambil

**Ukuran utamanya fasilitas aktif per 10.000 penduduk.** Jumlah mentah tidak adil untuk dibandingkan. Gubeng
punya 14 fasilitas aktif dan Mojo 12, tetapi penduduk Gubeng lebih dari tujuh kali penduduk Mojo.

**Rasio kecamatan dihitung dari totalnya.** Total fasilitas aktif dibagi total penduduk. Kalau rasio
kelurahan langsung dirata-rata, kelurahan kecil akan berbobot sama dengan kelurahan besar.

**Nilai nol dimunculkan lagi.** `crosstab` hanya menampilkan kombinasi yang ada di data. Jenis yang tidak
tersedia akan hilang dari tabel, padahal itu yang dicari.

**Nama berulang tetap dihitung, tetapi dampaknya diuji.** Kalau setiap nama hanya dihitung sekali, 156 baris
hilang. Delapan dari sepuluh kelurahan terendah tetap sama, jadi gambaran besarnya tidak berubah.

**Perhitungan dan gambar dipisah.** `FacilityVisualizer` menerima `FacilityAnalyzer` dan tidak menghitung
rasio sendiri. Angka di tabel dan di grafik jadi selalu sama. Cara ini disebut komposisi: satu kelas memakai
objek dari kelas lain.

**Marun untuk pokok grafik, merah muda untuk pembanding.** Warna dipakai untuk menunjukkan apa yang harus
dilihat dulu, bukan sebagai hiasan.

## Istilah

- **EDA (exploratory data analysis)**: melihat data dari beberapa sisi sebelum menguji apa pun.
- **Rasio per 10.000 penduduk**: jumlah fasilitas dibagi penduduk, lalu dikali 10.000.
- **Boxplot**: kotaknya berisi 50% data di tengah, dan garis di dalamnya adalah median.
- **Heatmap**: tabel yang nilainya juga ditunjukkan dengan gelap-terangnya warna.
- **Analisis sensitivitas**: mengulang hitungan dengan asumsi lain untuk melihat apakah kesimpulannya berubah.

## Pertanyaan latihan

1. Mengapa rasio Bubutan bisa sangat tinggi, padahal selisih jumlah fasilitasnya tidak sejauh itu?
2. Kenjeran memuat kelurahan dengan rasio terendah, tetapi rasio kecamatannya biasa saja. Mengapa?
3. Kapan fasilitas per km² lebih berguna daripada fasilitas per 10.000 penduduk?
4. Apa yang bisa salah kalau kita menyimpulkan hubungan antarvariabel hanya dari diagram sebar?
