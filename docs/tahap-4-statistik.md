# Catatan tahap 4: analisis statistik

Tahap ini menjawab soal 4 dan melengkapi grafik soal 5. Mulai dari bagian 4 di
`notebooks/analisis_fasilitas_umum.ipynb`, lalu lihat `stat_tests.py`.

## Yang ditemukan

| Pertanyaan | Uji | P-value | Efek | Jawaban |
| --- | --- | --- | --- | --- |
| Fasilitas bertambah seiring penduduk? | Spearman | 0,54 | rho 0,10 | Tidak terbukti |
| Dibagi sebanding dengan penduduk? | Chi-square kecocokan | hampir 0 | w 0,66 | Tidak sebanding |
| Dibagi sama rata per kelurahan? | Chi-square kecocokan | 0,21 | w 0,30 | Tidak bisa ditolak |
| Status bergantung pada jenis? | Chi-square independensi | 0,53 | V 0,08 | Tidak terbukti |
| Kapasitas berbeda antar jenis? | Kruskal-Wallis | 0,12 | ε² 0,01 | Tidak terbukti |

Fasilitas tampak dibagi per kelurahan, bukan menurut jumlah penduduknya. Akibatnya, 51% penduduk di kelurahan
dengan rasio terendah hanya mendapat 31% fasilitas aktif. Indeks Gini-nya 0,29.

## Keputusan yang diambil

**Uji statistik punya kelas sendiri.** Di rencana awal, uji ini masuk ke `FacilityAnalyzer`. Setelah ditulis,
tugasnya ternyata berbeda: `FacilityAnalyzer` menghitung kondisi, sedangkan `StatisticalTester` menilai apakah
kondisinya bisa kebetulan. Kalau digabung, satu kelas punya dua alasan untuk berubah.

**Setiap uji mengembalikan bentuk yang sama.** `HypothesisTest` selalu memuat hipotesis, syarat, p-value, dan
ukuran efek. Uji baru tidak bisa dibuat tanpa mengisi semuanya.

**Metodenya tidak membutuhkan distribusi normal.** Uji Shapiro-Wilk menolak kenormalan rasio fasilitas, jadi
Spearman dipakai sebagai pengganti Pearson, dan Kruskal-Wallis sebagai pengganti ANOVA.

**Penduduk tidak dikorelasikan dengan rasionya.** Rasio dihitung dengan membagi jumlah penduduk, jadi
hubungan negatif pasti muncul walaupun datanya acak. Yang diuji adalah jumlah fasilitasnya.

**Hasil yang tidak signifikan tetap ditulis.** Kalau hanya yang signifikan yang dilaporkan, pembaca akan
mengira semua dugaan terbukti.

## Istilah

- **P-value**: peluang melihat hasil seekstrem ini kalau hipotesis nol benar. Ini bukan peluang bahwa
  hipotesis nol benar.
- **Ukuran efek**: kuatnya pola. P-value bisa kecil hanya karena datanya banyak, jadi keduanya dibaca bersama.
- **Selang kepercayaan**: rentang nilai yang masih masuk akal menurut data.
- **Kurva Lorenz**: bagian penduduk di sumbu datar, bagian fasilitas di sumbu tegak.
- **Aturan Cochran**: chi-square layak dipakai kalau paling banyak 20% nilai harapan di bawah 5 dan tidak ada
  yang di bawah 1.

## Pertanyaan latihan

1. Mengapa "p = 0,54" tidak boleh dibaca sebagai "terbukti tidak ada hubungan"?
2. Kita menjalankan lima uji. Apa risikonya kalau jumlahnya menjadi lima puluh?
3. Apa beda Gini 0,29 yang disebabkan satu kelurahan ekstrem dengan yang disebabkan selisih kecil di mana-mana?
4. Mengapa korelasi antara penduduk dan rasio fasilitas pasti cenderung negatif?
