from pathlib import Path

import pytest
from matplotlib.colors import to_hex

from fasilitas_umum import CleanDatasets, DataIntegrator, FacilityAnalyzer, FacilityVisualizer
from fasilitas_umum.visualizer import MAROON


@pytest.fixture(scope="module")
def visualizer(real_clean: CleanDatasets) -> FacilityVisualizer:
    return FacilityVisualizer(FacilityAnalyzer(DataIntegrator().integrate(real_clean)), highlight=5)


def test_all_charts_are_saved_as_png(visualizer: FacilityVisualizer, tmp_path: Path) -> None:
    paths = visualizer.save_all(tmp_path / "figures")

    assert len(paths) == 8
    assert all(path.read_bytes().startswith(b"\x89PNG") for path in paths)


def test_ranking_highlights_the_lowest_villages(visualizer: FacilityVisualizer) -> None:
    bars = visualizer.village_ranking().axes[0].containers[0].get_children()
    heights = [bar.get_height() for bar in bars]  # type: ignore[attr-defined]
    dark = [
        height
        for bar, height in zip(bars, heights, strict=True)
        if to_hex(bar.get_facecolor()) == MAROON  # type: ignore[attr-defined]
    ]

    assert len(heights) == 40
    assert sorted(dark) == sorted(heights)[:5]


def test_map_skips_facilities_without_valid_coordinates(visualizer: FacilityVisualizer) -> None:
    points = visualizer.facility_map().axes[0].collections

    assert sum(group.get_offsets().shape[0] for group in points) == 864  # type: ignore[union-attr]
