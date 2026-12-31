"""Membuat grafik dari hasil analisis fasilitas."""

from collections.abc import Callable
from pathlib import Path

import seaborn as sns
from matplotlib.axes import Axes
from matplotlib.figure import Figure

from fasilitas_umum.analyzer import ACTIVE, PER_RESIDENTS, FacilityAnalyzer
from fasilitas_umum.planner import PriorityPlanner

MAROON = "#5b2333"
PINK = "#d9c2c7"
YELLOW = "#c98b1b"
STATUS_COLORS = {ACTIVE: MAROON, "RENOVASI": PINK, "TUTUP": "#efe8e0"}
INK = "#2a2326"
MUTED = "#6b6064"
GRID = "#e8e3e4"
TOP_PRIORITIES = 5
RATIO_LABEL = f"Fasilitas aktif per {PER_RESIDENTS:,} penduduk".replace(",", ".")


class FacilityVisualizer:
    """Membuat satu grafik untuk satu pesan.

    Setiap method mengembalikan `Figure`, jadi grafik yang sama bisa tampil di
    notebook dan disimpan sebagai gambar. Marun menandai data yang menjadi pokok
    grafik, merah muda pembandingnya, dan kuning hal yang perlu diperhatikan.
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
        figure, ax = self._canvas(7, 3.8, "Bagian fasilitas yang aktif pada setiap jenis")
        left = shares[ACTIVE] * 0
        for status, color in STATUS_COLORS.items():
            bars = ax.barh(
                shares.index.str.title(),
                shares[status],
                left=left,
                height=0.6,
                color=color,
                edgecolor="white",
                linewidth=1.5,
                label=status.capitalize(),
            )
            ink = "white" if status == ACTIVE else INK
            ax.bar_label(bars, fmt="%.0f%%", label_type="center", color=ink, fontsize=9)
            left = left + shares[status]
        ax.set(xlim=(0, 100), xlabel="Persen dari seluruh fasilitas")
        ax.legend(ncols=3, loc="lower left", bbox_to_anchor=(0, 1), frameon=False, fontsize=9)
        self._keep_grid(ax, "x")
        return figure

    def village_ranking(self) -> Figure:
        """Batang peringkat: rasio fasilitas aktif setiap kelurahan."""
        villages = self._analyzer.village_summary()
        ratios = villages["aktif_per_10rb"]
        average = self._analyzer.city_ratio()
        plain = max(len(villages) - self._highlight, 0)
        colors = [MAROON] * (len(villages) - plain) + [PINK] * plain
        figure, ax = self._canvas(7, 4.6, f"{RATIO_LABEL}, {self._highlight} terendah lebih gelap")
        ax.bar(villages["nama_kelurahan"].str.title(), ratios, width=0.7, color=colors)
        # Cukup kedua ujungnya yang diberi angka. Nilai lengkapnya ada di tabel.
        for column in (0, len(villages) - 1):
            value = ratios.iloc[column]
            ax.text(column, value + 2, self._number(value), ha="center", color=INK, fontsize=9)
        ax.axhline(average, color=YELLOW, linewidth=1.5, linestyle=(0, (6, 4)))
        ax.annotate(
            f"Seluruh wilayah: {self._number(average)}",
            (0, average),
            xycoords=("axes fraction", "data"),
            xytext=(4, 5),
            textcoords="offset points",
            color=INK,
            fontsize=9,
        )
        ax.margins(x=0.01)
        self._keep_grid(ax, "y")
        ax.tick_params(axis="x", labelrotation=90, labelsize=8)
        return figure

    def type_heatmap(self) -> Figure:
        """Heatmap: jumlah fasilitas aktif per kecamatan dan jenis."""
        counts = self._analyzer.active_by_type("nama_kecamatan")
        counts = counts.rename(index=str.title, columns=str.title)
        figure, ax = self._canvas(7, 4.6, "Jumlah fasilitas aktif per kecamatan dan jenis")
        sns.heatmap(
            counts,
            ax=ax,
            annot=True,
            fmt="d",
            cmap=sns.light_palette(MAROON, as_cmap=True),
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
        priorities = PriorityPlanner(self._analyzer).priorities().head(TOP_PRIORITIES)
        chosen = villages.index.isin(priorities.index)
        figure, ax = self._canvas(7, 4.4, "Jumlah penduduk dan fasilitas aktif di setiap kelurahan")
        for rows, color, label in (
            (villages[~chosen], MAROON, "Kelurahan lain"),
            (villages[chosen], YELLOW, f"{TOP_PRIORITIES} prioritas teratas"),
        ):
            ax.scatter(
                rows["jumlah_penduduk"],
                rows["aktif"],
                s=60,
                color=color,
                edgecolor="white",
                linewidth=1.5,
                label=label,
            )
        # Garis berhenti di jumlah fasilitas terbanyak supaya skalanya tidak melebar.
        limit = villages["aktif"].max()
        ax.plot(
            [0, limit / self._analyzer.city_ratio() * PER_RESIDENTS],
            [0, limit],
            color=MUTED,
            linewidth=1.5,
            linestyle=(0, (6, 4)),
            label="Kalau sebanding dengan penduduk",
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
        ax.legend(ncols=3, loc="lower left", bbox_to_anchor=(0, 1), frameon=False, fontsize=9)
        self._keep_grid(ax, "both")
        return figure

    def capacity_boxplot(self) -> Figure:
        """Boxplot: sebaran kapasitas setiap jenis fasilitas."""
        known = self._analyzer.facilities.dropna(subset=["kapasitas"])
        medians = known.groupby("jenis_lokasi")["kapasitas"].median().sort_values(ascending=False)
        figure, ax = self._canvas(7, 4.2, "Sebaran kapasitas pada setiap jenis fasilitas")
        ax.boxplot(
            [known.loc[known["jenis_lokasi"] == kind, "kapasitas"] for kind in medians.index],
            orientation="horizontal",
            widths=0.5,
            patch_artist=True,
            boxprops={"facecolor": PINK, "edgecolor": MAROON},
            medianprops={"color": MAROON, "linewidth": 2},
            whiskerprops={"color": MAROON},
            capprops={"color": MAROON},
        )
        ax.set_yticks(range(1, len(medians) + 1), [name.title() for name in medians.index])
        ax.set(xlabel="Kapasitas (satuan tidak disebutkan di data)", ylabel="")
        self._keep_grid(ax, "x")
        return figure

    def facility_map(self) -> Figure:
        """Peta titik: lokasi fasilitas dan kelurahan dengan rasio terendah."""
        located = self._analyzer.facilities[self._analyzer.facilities["koordinat_valid"]]
        active = located["status_operasional"] == ACTIVE
        figure, ax = self._canvas(7, 7, "Lokasi fasilitas dan kelurahan dengan rasio terendah")
        for rows, color, label in (
            (located[~active], PINK, "Tidak aktif"),
            (located[active], MAROON, "Aktif"),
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
        figure, ax = self._canvas(6, 5.4, f"Ketimpangan fasilitas aktif, indeks Gini {gini}")
        ax.fill_between(population, facilities, population, color=PINK, alpha=0.5, linewidth=0)
        ax.plot([0, 100], [0, 100], color=MUTED, linewidth=1.5, linestyle=(0, (6, 4)))
        ax.plot(population, facilities, color=MAROON, linewidth=2)
        half = curve[population >= 50].iloc[0]
        x, y = half["bagian_penduduk"], half["bagian_fasilitas"]
        ax.plot([x, x, 0], [0, y, y], color=YELLOW, linewidth=1.5)
        ax.plot(x, y, "o", color=YELLOW, markersize=7)
        ax.text(48, 54, "Merata sempurna", ha="right", color=MUTED, fontsize=9)
        ax.text(
            x + 4,
            y - 2,
            f"{x:.0f}% penduduk mendapat\n{y:.0f}% fasilitas aktif",
            va="top",
            color=INK,
            fontsize=9,
        )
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
        figure, ax = self._canvas(7, 4.4, "Fasilitas aktif yang kurang dan cara menutupnya")
        left = plan["kekurangan"] * 0
        for step, color, ink, label in (
            ("selesaikan_renovasi", PINK, INK, "Selesaikan renovasi"),
            ("buka_kembali", MAROON, "white", "Buka kembali"),
            ("bangun_baru", YELLOW, INK, "Bangun baru"),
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
