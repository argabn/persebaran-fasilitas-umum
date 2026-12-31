"""Menggabungkan dataset bersih berdasarkan kode wilayah."""

from dataclasses import dataclass
from typing import Literal

import pandas as pd

from fasilitas_umum.cleaner import CleanDatasets
from fasilitas_umum.exceptions import IntegrationError


@dataclass(frozen=True)
class IntegratedDatasets:
    """Hasil penggabungan.

    Attributes:
        villages: Satu baris per kelurahan, berisi wilayah dan kependudukan.
        facilities: Satu baris per fasilitas, dilengkapi data kelurahannya.
    """

    villages: pd.DataFrame
    facilities: pd.DataFrame


class DataIntegrator:
    """Menggabungkan wilayah, kependudukan, dan fasilitas lewat `kode_desa`."""

    KEY = "kode_desa"

    def integrate(self, clean: CleanDatasets) -> IntegratedDatasets:
        """Gabungkan ketiga dataset tanpa menambah atau menghilangkan baris.

        Raises:
            IntegrationError: Kode tidak unik, atau ada kode yang tidak punya pasangan.
        """
        # Jumlah penduduk ada di kedua tabel dan nilainya sama, jadi cukup satu yang dibawa.
        regions = clean.regions.drop(columns="jumlah_penduduk")
        villages = self._merge(regions, clean.population, "one_to_one")
        facilities = self._merge(clean.facilities, villages, "many_to_one")
        return IntegratedDatasets(villages=villages, facilities=facilities)

    def _merge(
        self,
        left: pd.DataFrame,
        right: pd.DataFrame,
        relation: Literal["one_to_one", "many_to_one"],
    ) -> pd.DataFrame:
        unmatched = sorted(set(left[self.KEY]) - set(right[self.KEY]))
        if unmatched:
            raise IntegrationError(f"Kode tanpa pasangan: {unmatched}")
        try:
            return left.merge(right, on=self.KEY, how="left", validate=relation)
        except pd.errors.MergeError as error:
            raise IntegrationError(f"Kode wilayah tidak unik: {error}") from error
