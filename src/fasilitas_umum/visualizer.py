"""Membuat grafik dari hasil analisis fasilitas."""

from collections.abc import Callable
from pathlib import Path

import seaborn as sns
from matplotlib.axes import Axes
from matplotlib.figure import Figure

from fasilitas_umum.analyzer import ACTIVE, PER_RESIDENTS, FacilityAnalyzer
from fasilitas_umum.planner import PriorityPlanner

BLUE = "#257de0"
LIGHT_BLUE = "#b6d5f8"
DARK_BLUE = "#1757ac"
GRAY = "#c2c2c2"
STATUS_COLORS = {ACTIVE: BLUE, "RENOVASI": "#8c8c8c", "TUTUP": "#d4d4d4"}
INK = "#191919"
MUTED = "#666666"
GRID = "#e7e7e7"
RATIO_LABEL = f"Fasilitas aktif per {PER_RESIDENTS:,} penduduk".replace(",", ".")


class FacilityVisualizer:
    """Membuat satu grafik untuk satu pesan.

    Setiap method mengembalikan `Figure`, jadi grafik yang sama bisa tampil di
    notebook dan disimpan sebagai gambar. Warna biru selalu menandai data yang
    menjadi pokok grafik, sedangkan abu-abu adalah pembandingnya.
    """

    def __init__(self, analyzer: FacilityAnalyzer, highlight: int = 10) -> None:
        """Simpan sumber angka untuk semua grafik.

        Args:
            analyzer: Penghitung ringkasan fasilitas.
            highlight: Banyaknya kelurahan dengan rasio terendah yang disorot.
        """
        self._analyzer = analyzer
        self._highlight = highlight

    def save_all(self, folder: Path) -> list[Path]:
        """Simpan semua grafik sebagai PNG dan kembalikan lokasinya."""
        charts: dict[str, Callable[[], Figure]] = {
            "01_status_per_jenis": self.status_by_type,
            "02_peringkat_kelurahan": self.village_ranking,
            "03_jenis_per_kecamatan": self.type_heatmap,
            "04_penduduk_dan_fasilitas": self.population_scatter,
            "05_kapasitas_per_jenis": self.capacity_boxplot,
            "06_peta_fasilitas": self.facility_map,
            "07_kurva_lorenz": self.lorenz_curve,
            "08_prioritas_kelurahan": self.priority_steps,
        }
        folder.mkdir(parents=True, exist_ok=True)
        paths = []
        for name, draw in charts.items():
            path = folder / f"{name}.png"
            draw().savefig(path, dpi=150)
            paths.append(path)
        return paths

    def status_by_type(self) -> Figure:
        """Batang bertumpuk: bagian fasilitas yang aktif pada setiap jenis."""
        counts = self._analyzer.status_by_type().reindex(columns=list(STATUS_COLORS), fill_value=0)
        shares = counts.div(counts.sum(axis=1), axis=0).mul(100).sort_values(ACTIVE)
        figure, ax = self._canvas(8, 4.5, "Bagian fasilitas yang aktif pada setiap jenis")
        left = shares[ACTIVE] * 0
        for status, color in STATUS_COLORS.items():
            ax.barh(
                shares.index.str.title(),
                shares[status],
                left=left,
                height=0.6,
                color=color,
                edgecolor="white",
                linewidth=1.5,
                label=status.capitalize(),
            )
            left = left + shares[status]
        for row, value in enumerate(shares[ACTIVE]):
            ax.text(2, row, f"{value:.0f}%", va="center", color="white", fontsize=9)
        ax.set(xlim=(0, 100), xlabel="Persen dari seluruh fasilitas")
        ax.legend(ncols=3, loc="lower left", bbox_to_anchor=(0, 1), frameon=False, fontsize=9)
        self._keep_grid(ax, "x")
        return figure

    def village_ranking(self) -> Figure:
        """Batang peringkat: rasio fasilitas aktif setiap kelurahan."""
        villages = self._analyzer.village_summary().iloc[::-1]
        ratios = villages["aktif_per_10rb"]
        average = self._analyzer.city_ratio()
        plain = max(len(villages) - self._highlight, 0)
        colors = [GRAY] * plain + [BLUE] * (len(villages) - plain)
        figure, ax = self._canvas(8, 9, f"{RATIO_LABEL}, {self._highlight} terendah berwarna biru")
        ax.barh(villages["nama_kelurahan"].str.title(), ratios, height=0.65, color=colors)
        for row, value in enumerate(ratios):
            if row >= plain or row == 0:
                ax.text(value + 0.6, row, self._number(value), va="center", color=INK, fontsize=8)
        ax.axvline(average, color=MUTED, linewidth=1.5, linestyle=(0, (6, 4)))
        ax.annotate(
            f"Seluruh wilayah: {self._number(average)}",
            (average, 0.5),
            xycoords=("data", "axes fraction"),
            xytext=(6, 0),
            textcoords="offset points",
            color=MUTED,
            fontsize=9,
        )
        ax.set(xlabel=RATIO_LABEL)
        ax.margins(y=0.01)
        self._keep_grid(ax, "x")
        return figure

    def type_heatmap(self) -> Figure:
        """Heatmap: jumlah fasilitas aktif per kecamatan dan jenis."""
        counts = self._analyzer.active_by_type("nama_kecamatan")
        counts = counts.rename(index=str.title, columns=str.title)
        figure, ax = self._canvas(8.5, 5.5, "Jumlah fasilitas aktif per kecamatan dan jenis")
        sns.heatmap(
            counts,
            ax=ax,
            annot=True,
            fmt="d",
            cmap=sns.light_palette(BLUE, as_cmap=True),
            vmin=0,
            linewidths=1.5,
            linecolor="white",
            cbar_kws={"label": "Fasilitas aktif"},
        )
        ax.set(xlabel="", ylabel="")
        ax.tick_params(length=0)
        for label in ax.get_xticklabels():
            label.set(rotation=35, ha="right")
        return figure

    def population_scatter(self) -> Figure:
        """Diagram sebar: jumlah penduduk terhadap jumlah fasilitas aktif."""
        villages = self._analyzer.village_summary()
        figure, ax = self._canvas(8, 5, "Jumlah penduduk dan fasilitas aktif di setiap kelurahan")
        ax.scatter(
            villages["jumlah_penduduk"],
            villages["aktif"],
            s=60,
            color=BLUE,
            edgecolor="white",
            linewidth=1.5,
        )
        # Cukup kedua ujung peringkat yang diberi nama, supaya labelnya tidak bertumpuk.
        for _, village in villages.iloc[[0, -1]].iterrows():
            ax.annotate(
                village["nama_kelurahan"].title(),
                (village["jumlah_penduduk"], village["aktif"]),
                xytext=(8, 0),
                textcoords="offset points",
                va="center",
                color=INK,
                fontsize=9,
            )
        ax.set(xlabel="Jumlah penduduk", ylabel="Fasilitas aktif", ylim=(0, None))
        ax.set_xlim(left=0)
        ax.xaxis.set_major_formatter(lambda value, _: f"{value:,.0f}".replace(",", "."))
        self._keep_grid(ax, "both")
        return figure

    def capacity_boxplot(self) -> Figure:
        """Boxplot: sebaran kapasitas setiap jenis fasilitas."""
        known = self._analyzer.facilities.dropna(subset=["kapasitas"])
        medians = known.groupby("jenis_lokasi")["kapasitas"].median().sort_values(ascending=False)
        figure, ax = self._canvas(8, 4.5, "Sebaran kapasitas pada setiap jenis fasilitas")
        ax.boxplot(
            [known.loc[known["jenis_lokasi"] == kind, "kapasitas"] for kind in medians.index],
            orientation="horizontal",
            widths=0.5,
            patch_artist=True,
            boxprops={"facecolor": LIGHT_BLUE, "edgecolor": DARK_BLUE},
            medianprops={"color": DARK_BLUE, "linewidth": 2},
            whiskerprops={"color": DARK_BLUE},
            capprops={"color": DARK_BLUE},
        )
        ax.set_yticks(range(1, len(medians) + 1), [name.title() for name in medians.index])
        ax.set(xlabel="Kapasitas (satuan tidak disebutkan di data)", ylabel="")
        self._keep_grid(ax, "x")
        return figure

    def facility_map(self) -> Figure:
        """Peta titik: lokasi fasilitas dan kelurahan dengan rasio terendah."""
        located = self._analyzer.facilities[self._analyzer.facilities["koordinat_valid"]]
        active = located["status_operasional"] == ACTIVE
        figure, ax = self._canvas(8, 8, "Lokasi fasilitas dan kelurahan dengan rasio terendah")
        for rows, color, label in (
            (located[~active], GRAY, "Tidak aktif"),
            (located[active], BLUE, "Aktif"),
        ):
            ax.scatter(
                rows["longitude"],
                rows["latitude"],
                s=28,
                color=color,
                edgecolor="white",
                linewidth=0.6,
                label=label,
            )
        lowest = self._analyzer.village_summary().head(self._highlight)
        for _, village in lowest.iterrows():
            ax.annotate(
                village["nama_kelurahan"].title(),
                (village["longitude_pusat"], village["latitude_pusat"]),
                ha="center",
                va="center",
                color=INK,
                fontsize=8,
                bbox={"boxstyle": "round,pad=0.25", "facecolor": "white", "edgecolor": MUTED},
            )
        # Satu derajat bujur dan lintang hampir sama panjang di dekat khatulistiwa.
        ax.set_aspect("equal")
        ax.set(xlabel="Longitude", ylabel="Latitude")
        ax.legend(ncols=2, loc="lower left", bbox_to_anchor=(0, 1), frameon=False, fontsize=9)
        self._keep_grid(ax, "both")
        return figure

    def lorenz_curve(self) -> Figure:
        """Kurva Lorenz: seberapa jauh pembagian fasilitas dari kondisi merata."""
        curve = self._analyzer.lorenz_curve() * 100
        population, facilities = curve["bagian_penduduk"], curve["bagian_fasilitas"]
        gini = f"{self._analyzer.gini():.2f}".replace(".", ",")
        figure, ax = self._canvas(6.5, 6, f"Ketimpangan fasilitas aktif, indeks Gini {gini}")
        ax.fill_between(
            population, facilities, population, color=LIGHT_BLUE, alpha=0.5, linewidth=0
        )
        ax.plot([0, 100], [0, 100], color=MUTED, linewidth=1.5, linestyle=(0, (6, 4)))
        ax.plot(population, facilities, color=BLUE, linewidth=2)
        ax.text(48, 54, "Merata sempurna", ha="right", color=MUTED, fontsize=9)
        ax.text(62, 36, "Kondisi sekarang", color=INK, fontsize=9)
        ax.set(
            xlim=(0, 100),
            ylim=(0, 100),
            xlabel="Persen penduduk, dari kelurahan dengan rasio terendah",
            ylabel="Persen fasilitas aktif",
        )
        ax.set_aspect("equal")
        self._keep_grid(ax, "both")
        return figure

    def priority_steps(self) -> Figure:
        """Batang bertumpuk: cara menutup kekurangan di kelurahan prioritas."""
        plan = PriorityPlanner(self._analyzer).priorities().head(self._highlight).iloc[::-1]
        names = plan["nama_kelurahan"].str.title()
        figure, ax = self._canvas(8, 5, "Fasilitas aktif yang kurang dan cara menutupnya")
        left = plan["kekurangan"] * 0
        for step, color, ink, label in (
            ("selesaikan_renovasi", LIGHT_BLUE, INK, "Selesaikan renovasi"),
            ("buka_kembali", BLUE, "white", "Buka kembali"),
            ("bangun_baru", DARK_BLUE, "white", "Bangun baru"),
        ):
            bars = ax.barh(
                names,
                plan[step],
                left=left,
                height=0.6,
                color=color,
                edgecolor="white",
                linewidth=1.5,
                label=label,
            )
            labels = [str(value) if value else "" for value in plan[step]]
            ax.bar_label(bars, labels, label_type="center", color=ink, fontsize=9)
            left = left + plan[step]
        for row, total in enumerate(plan["kekurangan"]):
            ax.text(total + 0.2, row, str(total), va="center", color=INK, fontsize=9)
        ax.set(xlabel="Tambahan fasilitas aktif untuk mencapai rasio seluruh wilayah")
        ax.legend(ncols=3, loc="lower left", bbox_to_anchor=(0, 1), frameon=False, fontsize=9)
        self._keep_grid(ax, "x")
        return figure

    @staticmethod
    def _canvas(width: float, height: float, title: str) -> tuple[Figure, Axes]:
        # Figure dibuat tanpa pyplot supaya tidak menumpuk di memori dan tidak
        # tampil dua kali di notebook.
        figure = Figure(figsize=(width, height), layout="constrained")
        figure.suptitle(title, x=0.01, ha="left", color=INK, fontsize=12, fontweight="bold")
        ax = figure.add_subplot()
        ax.tick_params(colors=MUTED, labelsize=9)
        ax.xaxis.label.set_color(MUTED)
        ax.yaxis.label.set_color(MUTED)
        return figure, ax

    @staticmethod
    def _keep_grid(ax: Axes, axis: str) -> None:
        ax.set_axisbelow(True)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0)
        if axis in ("x", "both"):
            ax.xaxis.grid(color=GRID, linewidth=0.8)
        if axis in ("y", "both"):
            ax.yaxis.grid(color=GRID, linewidth=0.8)

    @staticmethod
    def _number(value: float) -> str:
        return f"{value:.1f}".replace(".", ",")
