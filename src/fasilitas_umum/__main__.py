"""Titik masuk `python -m fasilitas_umum`, dijalankan dari folder utama project."""

from pathlib import Path

from fasilitas_umum.pipeline import DataPipeline


def main() -> None:
    """Olah data mentah dan simpan hasilnya."""
    result = DataPipeline(Path("data/raw"), Path("data/processed")).run()
    print(f"{len(result.villages)} kelurahan dan {len(result.facilities)} fasilitas tersimpan.")


if __name__ == "__main__":
    main()
