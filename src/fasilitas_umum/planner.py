"""Mengubah hasil analisis menjadi daftar prioritas."""

import numpy as np
import pandas as pd

from fasilitas_umum.analyzer import FacilityAnalyzer


class PriorityPlanner:
    """Menghitung kekurangan fasilitas dan cara menutupnya.

    Targetnya rasio seluruh wilayah saat ini, bukan standar pemerintah. Kekurangan
    ditutup dari langkah yang paling ringan: selesaikan renovasi, buka kembali yang
    tutup, lalu bangun baru kalau masih kurang.
    """

    def __init__(self, analyzer: FacilityAnalyzer) -> None:
        """Simpan sumber angka untuk menyusun prioritas.

        Args:
            analyzer: Penghitung ringkasan fasilitas.
        """
        self._analyzer = analyzer

    def priorities(self) -> pd.DataFrame:
        """Kelurahan di bawah target, diurutkan dari kekurangan terbesar.

        Kekurangan sudah memperhitungkan rasio dan jumlah penduduk sekaligus. Kalau
        nilainya sama, kelurahan yang kehilangan lebih banyak jenis didahulukan.
        """
        villages = self._analyzer.village_summary()
        # Dikalikan dulu baru dibagi, supaya pembulatan ke atas tidak meleset satu
        # karena galat desimal.
        fair_share = villages["aktif"].sum() * villages["jumlah_penduduk"]
        target = np.ceil(fair_share / villages["jumlah_penduduk"].sum()).astype(int)
        gap = (target - villages["aktif"]).clip(lower=0)

        renovation = gap.clip(upper=self._count_status("RENOVASI", villages.index))
        reopening = (gap - renovation).clip(upper=self._count_status("TUTUP", villages.index))
        plan = villages[
            ["nama_kecamatan", "nama_kelurahan", "jumlah_penduduk", "aktif", "aktif_per_10rb"]
        ].assign(
            target=target,
            kekurangan=gap,
            selesaikan_renovasi=renovation,
            buka_kembali=reopening,
            bangun_baru=gap - renovation - reopening,
            jenis_tidak_ada=villages["jenis_tidak_ada"],
        )
        return plan[plan["kekurangan"] > 0].sort_values(
            ["kekurangan", "jenis_tidak_ada", "aktif_per_10rb"], ascending=[False, False, True]
        )

    def missing_types(self) -> pd.DataFrame:
        """Jenis yang tidak punya fasilitas aktif di setiap kelurahan.

        Kolom `tidak_aktif` berisi jumlah fasilitas sejenis yang tutup atau
        direnovasi. Kalau nilainya nol, jenis itu tidak tercatat sama sekali di sana.
        """
        active = self._analyzer.active_by_type("kode_desa").stack()
        inactive = self._analyzer.facilities.groupby(["kode_desa", "jenis_lokasi"]).size()
        missing = active.index[active.to_numpy() == 0]
        names = self._analyzer.village_summary()["nama_kelurahan"]
        codes = missing.get_level_values("kode_desa")
        return pd.DataFrame(
            {
                "kode_desa": codes,
                "nama_kelurahan": names.reindex(codes).to_numpy(),
                "jenis_lokasi": missing.get_level_values("jenis_lokasi"),
                "tidak_aktif": inactive.reindex(missing, fill_value=0).to_numpy(),
            }
        )

    def _count_status(self, status: str, codes: pd.Index) -> pd.Series:
        facilities = self._analyzer.facilities
        matching = facilities[facilities["status_operasional"] == status]
        return matching.groupby("kode_desa").size().reindex(codes, fill_value=0)
