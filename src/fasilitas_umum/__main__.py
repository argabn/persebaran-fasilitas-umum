"""Titik masuk `python -m fasilitas_umum`, dijalankan dari folder utama project."""

from pathlib import Path

from fasilitas_umum.analyzer import FacilityAnalyzer
from fasilitas_umum.pipeline import DataPipeline
from fasilitas_umum.stat_tests import StatisticalTester
from fasilitas_umum.visualizer import FacilityVisualizer

TABLES_DIR = Path("reports/tables")


def main() -> None:
    """Olah data mentah, lalu simpan data bersih, tabel hasil, dan grafiknya."""
    result = DataPipeline(Path("data/raw"), Path("data/processed")).run()
    print(f"{len(result.villages)} kelurahan dan {len(result.facilities)} fasilitas tersimpan.")
    analyzer = FacilityAnalyzer(result)

    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    # Empat angka penting sudah cukup, dan membuat file ini sama di semua komputer.
    StatisticalTester(analyzer).run_all().to_csv(
        TABLES_DIR / "uji_statistik.csv", index=False, float_format="%.4g"
    )
    print("Hasil uji statistik tersimpan.")

    figures = FacilityVisualizer(analyzer).save_all(Path("reports/figures"))
    print(f"{len(figures)} grafik tersimpan.")


if __name__ == "__main__":
    main()
