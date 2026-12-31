"""Menghitung kondisi dan persebaran fasilitas di setiap wilayah."""

from dataclasses import replace

import pandas as pd

from fasilitas_umum.integrator import IntegratedDatasets

ACTIVE = "AKTIF"
PER_RESIDENTS = 10_000


class FacilityAnalyzer:
    """Merangkum fasilitas per kelurahan, kecamatan, dan jenis.

    Hanya fasilitas berstatus aktif yang dianggap melayani warga. Fasilitas yang
    tutup atau direnovasi tetap terlihat di kolom `total`.
    """

    def __init__(self, data: IntegratedDatasets) -> None:
        """Simpan data gabungan.

        Args:
            data: Hasil dari `DataIntegrator.integrate`.
        """
        self._data = data

    @property
    def facilities(self) -> pd.DataFrame:
        """Satu baris per fasilitas."""
        return self._data.facilities

    @property
    def active_facilities(self) -> pd.DataFrame:
        """Fasilitas yang berstatus aktif saja."""
        return self.facilities[self.facilities["status_operasional"] == ACTIVE]

    def village_summary(self) -> pd.DataFrame:
        """Ringkasan per kelurahan, diurutkan dari rasio terendah."""
        villages = self._data.villages[
            [
                "kode_desa",
                "nama_kecamatan",
                "nama_kelurahan",
                "jumlah_penduduk",
                "luas_wilayah",
                "latitude_pusat",
                "longitude_pusat",
            ]
        ].set_index("kode_desa")
        missing = self.active_by_type("kode_desa").eq(0).sum(axis=1)
        return self._add_ratios(villages, "kode_desa").assign(jenis_tidak_ada=missing)

    def district_summary(self) -> pd.DataFrame:
        """Ringkasan per kecamatan, diurutkan dari rasio terendah.

        Rasionya dihitung dari total kecamatan, bukan rata-rata rasio kelurahan.
        Dengan begitu kelurahan kecil tidak berbobot sama dengan kelurahan besar.
        """
        totals = self._data.villages.groupby("nama_kecamatan")[
            ["jumlah_penduduk", "luas_wilayah"]
        ].sum()
        return self._add_ratios(totals, "nama_kecamatan")

    def city_ratio(self) -> float:
        """Fasilitas aktif per 10.000 penduduk untuk seluruh wilayah."""
        population = float(self._data.villages["jumlah_penduduk"].sum())
        return len(self.active_facilities) / population * PER_RESIDENTS

    def lorenz_curve(self) -> pd.DataFrame:
        """Titik kurva Lorenz: bagian penduduk dan bagian fasilitas aktifnya.

        Kelurahan diurutkan dari rasio terendah, lalu keduanya dijumlahkan bertahap.
        """
        villages = self.village_summary()[["jumlah_penduduk", "aktif"]]
        shares = (villages.cumsum() / villages.sum()).reset_index(drop=True)
        start = pd.DataFrame({"jumlah_penduduk": [0.0], "aktif": [0.0]})
        return pd.concat([start, shares], ignore_index=True).rename(
            columns={"jumlah_penduduk": "bagian_penduduk", "aktif": "bagian_fasilitas"}
        )

    def gini(self) -> float:
        """Indeks Gini: 0 berarti merata, makin dekat 1 makin timpang."""
        curve = self.lorenz_curve()
        widths = curve["bagian_penduduk"].diff()
        heights = curve["bagian_fasilitas"].rolling(2).mean()
        return 1 - 2 * float((widths * heights).sum())

    def status_by_type(self) -> pd.DataFrame:
        """Jumlah fasilitas menurut jenis dan status."""
        return pd.crosstab(self.facilities["jenis_lokasi"], self.facilities["status_operasional"])

    def active_by_type(self, region: str) -> pd.DataFrame:
        """Jumlah fasilitas aktif menurut wilayah dan jenis.

        Args:
            region: Kolom wilayah, yaitu `kode_desa` atau `nama_kecamatan`.
        """
        counts = pd.crosstab(self.active_facilities[region], self.active_facilities["jenis_lokasi"])
        # Wilayah dan jenis tanpa fasilitas aktif hilang dari crosstab, padahal
        # justru itu yang dicari. Keduanya dimunculkan lagi dengan nilai nol.
        return counts.reindex(
            index=sorted(self._data.villages[region].unique()),
            columns=sorted(self.facilities["jenis_lokasi"].unique()),
            fill_value=0,
        )

    def without_repeated_names(self) -> "FacilityAnalyzer":
        """Analisis yang sama, tetapi nama berulang hanya dihitung sekali.

        Dipakai untuk menguji apakah kesimpulan berubah kalau fasilitas bernama
        sama ternyata memang data ganda.
        """
        repeated = self.facilities["nama_berulang"] & self.facilities.duplicated(
            ["nama_lokasi", "jenis_lokasi", "kode_desa"]
        )
        return FacilityAnalyzer(replace(self._data, facilities=self.facilities[~repeated]))

    def _add_ratios(self, regions: pd.DataFrame, key: str) -> pd.DataFrame:
        total = self.facilities.groupby(key).size().reindex(regions.index, fill_value=0)
        active = self.active_facilities.groupby(key).size().reindex(regions.index, fill_value=0)
        return regions.assign(
            total=total,
            aktif=active,
            persen_aktif=active / total * 100,
            aktif_per_10rb=active / regions["jumlah_penduduk"] * PER_RESIDENTS,
            aktif_per_km2=active / regions["luas_wilayah"],
        ).sort_values("aktif_per_10rb")
