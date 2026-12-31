"""Titik masuk `python -m fasilitas_umum`, dijalankan dari folder utama project."""

from pathlib import Path

from fasilitas_umum.analyzer import FacilityAnalyzer
from fasilitas_umum.pipeline import DataPipeline
from fasilitas_umum.visualizer import FacilityVisualizer


def main() -> None:
    """Olah data mentah, lalu simpan data bersih dan grafiknya."""
    result = DataPipeline(Path("data/raw"), Path("data/processed")).run()
    print(f"{len(result.villages)} kelurahan dan {len(result.facilities)} fasilitas tersimpan.")
    figures = FacilityVisualizer(FacilityAnalyzer(result)).save_all(Path("reports/figures"))
    print(f"{len(figures)} grafik tersimpan.")


if __name__ == "__main__":
    main()
