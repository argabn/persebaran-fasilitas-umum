"""Titik masuk `python -m fasilitas_umum`, dijalankan dari folder utama project."""

from pathlib import Path

from fasilitas_umum.analyzer import FacilityAnalyzer
from fasilitas_umum.pipeline import DataPipeline
from fasilitas_umum.planner import PriorityPlanner
from fasilitas_umum.stat_tests import StatisticalTester
from fasilitas_umum.visualizer import FacilityVisualizer

RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")
TABLES_DIR = Path("reports/tables")
FIGURES_DIR = Path("reports/figures")


def save_tables(analyzer: FacilityAnalyzer, folder: Path) -> int:
    """Simpan tabel hasil sebagai CSV dan kembalikan banyaknya."""
    planner = PriorityPlanner(analyzer)
    tables = {
        "uji_statistik": StatisticalTester(analyzer).run_all(),
        "prioritas_kelurahan": planner.priorities().reset_index(),
        "jenis_tidak_tersedia": planner.missing_types(),
    }
    folder.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        # Enam angka penting sudah cukup, dan membuat file ini sama di semua komputer.
        table.to_csv(folder / f"{name}.csv", index=False, float_format="%.6g")
    return len(tables)


def main() -> None:
    """Olah data mentah, lalu simpan data bersih, tabel hasil, dan grafiknya."""
    result = DataPipeline(RAW_DIR, PROCESSED_DIR).run()
    print(f"{len(result.villages)} kelurahan dan {len(result.facilities)} fasilitas tersimpan.")

    analyzer = FacilityAnalyzer(result)
    print(f"{save_tables(analyzer, TABLES_DIR)} tabel hasil tersimpan.")

    figures = FacilityVisualizer(analyzer).save_all(FIGURES_DIR)
    print(f"{len(figures)} grafik tersimpan.")


if __name__ == "__main__":
    main()
