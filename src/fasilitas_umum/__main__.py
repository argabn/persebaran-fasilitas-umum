"""Titik masuk `python -m fasilitas_umum`, dijalankan dari folder utama project."""

import logging
import os
from pathlib import Path

from fasilitas_umum.analyzer import FacilityAnalyzer
from fasilitas_umum.pipeline import DataPipeline
from fasilitas_umum.planner import PriorityPlanner
from fasilitas_umum.stat_tests import StatisticalTester
from fasilitas_umum.visualizer import FacilityVisualizer
from fasilitas_umum.warehouse import WarehouseLoader

RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")
TABLES_DIR = Path("reports/tables")
FIGURES_DIR = Path("reports/figures")

logger = logging.getLogger("fasilitas_umum")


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
    """Olah data mentah, muat ke database kalau ada, lalu simpan tabel dan grafik."""
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    result = DataPipeline(RAW_DIR, PROCESSED_DIR).run()
    logger.info(
        "%d kelurahan dan %d fasilitas lolos pemeriksaan kualitas",
        len(result.villages),
        len(result.facilities),
    )

    if database_url := os.getenv("DATABASE_URL"):
        WarehouseLoader(database_url).load(result)
        logger.info("Data dimuat ke PostgreSQL")
    else:
        logger.info("DATABASE_URL kosong, pemuatan ke PostgreSQL dilewati")

    analyzer = FacilityAnalyzer(result)
    logger.info("%d tabel hasil tersimpan", save_tables(analyzer, TABLES_DIR))
    figures = FacilityVisualizer(analyzer).save_all(FIGURES_DIR)
    logger.info("%d grafik tersimpan", len(figures))


if __name__ == "__main__":
    main()
