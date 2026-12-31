"""Menguji apakah pola di data nyata atau mungkin hanya kebetulan."""

from collections.abc import Callable
from dataclasses import asdict, dataclass
from math import atanh, sqrt, tanh

import pandas as pd
from scipy import stats

from fasilitas_umum.analyzer import FacilityAnalyzer

ALPHA = 0.05


@dataclass(frozen=True)
class HypothesisTest:
    """Hasil satu uji hipotesis.

    Attributes:
        pertanyaan: Hal yang ingin diketahui.
        metode: Nama uji.
        hipotesis_nol: Anggapan awal yang diuji.
        syarat: Syarat uji beserta kondisi datanya.
        statistik: Nilai statistik uji.
        p_value: Peluang melihat hasil seekstrem ini kalau hipotesis nol benar.
        ukuran_efek: Nama ukuran yang menunjukkan kuatnya pola.
        efek: Nilai ukuran efek.
    """

    pertanyaan: str
    metode: str
    hipotesis_nol: str
    syarat: str
    statistik: float
    p_value: float
    ukuran_efek: str
    efek: float

    @property
    def signifikan(self) -> bool:
        """Apakah hipotesis nol ditolak pada batas 5%."""
        return self.p_value < ALPHA


class StatisticalTester:
    """Menjalankan satu uji untuk setiap pertanyaan.

    Semua uji di sini tidak mensyaratkan data berdistribusi normal, karena rasio
    fasilitas antar kelurahan memang jauh dari normal.
    """

    def __init__(self, analyzer: FacilityAnalyzer) -> None:
        """Simpan sumber angka untuk semua uji.

        Args:
            analyzer: Penghitung ringkasan fasilitas.
        """
        self._analyzer = analyzer

    def run_all(self) -> pd.DataFrame:
        """Jalankan semua uji dan susun hasilnya menjadi tabel."""
        tests: tuple[Callable[[], HypothesisTest], ...] = (
            self.population_correlation,
            self.population_fit,
            self.equal_share_fit,
            self.status_by_type,
            self.capacity_by_type,
        )
        results = [test() for test in tests]
        return pd.DataFrame([asdict(item) | {"signifikan": item.signifikan} for item in results])

    def normality(self) -> pd.DataFrame:
        """Statistik deskriptif dan uji Shapiro-Wilk untuk ukuran per kelurahan."""
        columns = ["jumlah_penduduk", "aktif", "aktif_per_10rb"]
        villages = self._analyzer.village_summary()[columns]
        shapiro = {name: stats.shapiro(villages[name]) for name in columns}
        return villages.agg(["mean", "median", "std", "skew"]).T.assign(
            shapiro_w=pd.Series({name: float(test.statistic) for name, test in shapiro.items()}),
            p_value=pd.Series({name: float(test.pvalue) for name, test in shapiro.items()}),
        )

    def population_correlation(self) -> HypothesisTest:
        """Spearman: apakah kelurahan berpenduduk banyak punya lebih banyak fasilitas."""
        villages = self._analyzer.village_summary()
        result = stats.spearmanr(villages["jumlah_penduduk"], villages["aktif"])
        return HypothesisTest(
            pertanyaan="Apakah fasilitas aktif bertambah seiring jumlah penduduk?",
            metode="Korelasi Spearman",
            hipotesis_nol="Tidak ada hubungan antara keduanya",
            syarat=f"Data bisa diurutkan dan saling bebas ({len(villages)} kelurahan)",
            statistik=float(result.statistic),
            p_value=float(result.pvalue),
            ukuran_efek="rho",
            efek=float(result.statistic),
        )

    def correlation_interval(self) -> tuple[float, float]:
        """Selang kepercayaan 95% untuk korelasi Spearman.

        Memakai transformasi Fisher dengan galat baku dari Bonett dan Wright (2000).
        """
        rho = self.population_correlation().efek
        count = len(self._analyzer.village_summary())
        margin = float(stats.norm.ppf(1 - ALPHA / 2)) * sqrt((1 + rho**2 / 2) / (count - 3))
        return tanh(atanh(rho) - margin), tanh(atanh(rho) + margin)

    def population_fit(self) -> HypothesisTest:
        """Chi-square: apakah pembagian fasilitas sebanding dengan penduduk."""
        villages = self._analyzer.village_summary()
        shares = villages["jumlah_penduduk"] / villages["jumlah_penduduk"].sum()
        return self._goodness_of_fit(
            villages["aktif"],
            shares,
            "Apakah fasilitas aktif dibagi sebanding dengan jumlah penduduk?",
            "Bagian fasilitas tiap kelurahan sama dengan bagian penduduknya",
        )

    def equal_share_fit(self) -> HypothesisTest:
        """Chi-square: apakah setiap kelurahan mendapat jumlah yang kurang lebih sama."""
        active = self._analyzer.village_summary()["aktif"]
        return self._goodness_of_fit(
            active,
            pd.Series(1 / len(active), index=active.index),
            "Apakah fasilitas aktif dibagi sama rata per kelurahan?",
            "Setiap kelurahan punya peluang yang sama untuk mendapat fasilitas",
        )

    def status_by_type(self) -> HypothesisTest:
        """Chi-square: apakah status berkaitan dengan jenis fasilitas."""
        table = self._analyzer.status_by_type()
        result = stats.chi2_contingency(table)
        return HypothesisTest(
            pertanyaan="Apakah status berkaitan dengan jenis fasilitas?",
            metode="Chi-square independensi",
            hipotesis_nol="Status tidak bergantung pada jenis",
            syarat=self._expected_count_note(pd.Series(result.expected_freq.ravel())),
            statistik=float(result.statistic),
            p_value=float(result.pvalue),
            ukuran_efek="Cramér's V",
            efek=float(stats.contingency.association(table, method="cramer")),
        )

    def capacity_by_type(self) -> HypothesisTest:
        """Kruskal-Wallis: apakah kapasitas berbeda antar jenis fasilitas."""
        known = self._analyzer.facilities.dropna(subset=["kapasitas"])
        groups = [group["kapasitas"] for _, group in known.groupby("jenis_lokasi")]
        result = stats.kruskal(*groups)
        return HypothesisTest(
            pertanyaan="Apakah kapasitas berbeda antar jenis fasilitas?",
            metode="Kruskal-Wallis",
            hipotesis_nol="Kapasitas semua jenis berasal dari sebaran yang sama",
            syarat=f"Minimal 5 data per kelompok (paling sedikit {min(map(len, groups))})",
            statistik=float(result.statistic),
            p_value=float(result.pvalue),
            ukuran_efek="epsilon kuadrat",
            efek=float(result.statistic) / (len(known) - 1),
        )

    def _goodness_of_fit(
        self, observed: pd.Series, shares: pd.Series, question: str, null_hypothesis: str
    ) -> HypothesisTest:
        expected = shares * observed.sum()
        result = stats.chisquare(observed, expected)
        return HypothesisTest(
            pertanyaan=question,
            metode="Chi-square kecocokan",
            hipotesis_nol=null_hypothesis,
            syarat=self._expected_count_note(expected),
            statistik=float(result.statistic),
            p_value=float(result.pvalue),
            ukuran_efek="Cohen's w",
            efek=sqrt(float(result.statistic) / float(observed.sum())),
        )

    @staticmethod
    def _expected_count_note(expected: pd.Series) -> str:
        # Aturan Cochran: pendekatan chi-square masih layak kalau paling banyak 20%
        # nilai harapan di bawah 5 dan tidak ada yang di bawah 1.
        small = float((expected < 5).mean())
        status = "terpenuhi" if small <= 0.2 and expected.min() >= 1 else "tidak terpenuhi"
        return f"Maksimal 20% nilai harapan di bawah 5 ({status}, {small:.0%})"
