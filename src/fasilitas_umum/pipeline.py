"""Mengolah data mentah menjadi data bersih dalam satu perintah."""

from pathlib import Path

from fasilitas_umum.cleaner import DataCleaner
from fasilitas_umum.integrator import DataIntegrator, IntegratedDatasets
from fasilitas_umum.loader import DataLoader
from fasilitas_umum.quality import DataQualityChecker


class DataPipeline:
    """Menjalankan baca, bersihkan, periksa, gabungkan, lalu simpan."""

    def __init__(self, raw_dir: Path, processed_dir: Path) -> None:
        """Simpan lokasi folder.

        Args:
            raw_dir: Folder CSV mentah.
            processed_dir: Folder untuk menyimpan hasil.
        """
        self._raw_dir = raw_dir
        self._processed_dir = processed_dir

    def run(self) -> IntegratedDatasets:
        """Jalankan semua langkah dan simpan hasilnya sebagai CSV."""
        clean = DataCleaner(DataLoader(self._raw_dir).load_all()).clean()
        DataQualityChecker().ensure(clean)
        result = DataIntegrator().integrate(clean)

        self._processed_dir.mkdir(parents=True, exist_ok=True)
        for name, frame in (
            ("kelurahan", result.villages),
            ("fasilitas", result.facilities),
            ("catatan_pembersihan", clean.log),
        ):
            frame.to_csv(self._processed_dir / f"{name}.csv", index=False)
        return result
