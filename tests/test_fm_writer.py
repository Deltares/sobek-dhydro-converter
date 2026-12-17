from pathlib import Path

import pytest

from sobek_dhydro_converter.writer_dflowfm.fm_writer import FMWriter
from sobek_dhydro_converter.writer_dflowfm.models import FMModel


@pytest.mark.unit
@pytest.mark.parametrize(
    "separator", [" ", "\t", "   "], ids=["space", "tab", "multiple-spaces"]
)
def test_shifted_boundary_timeseries_accepts_whitespace_separators(
    tmp_path: Path, separator: str
) -> None:
    source = tmp_path / "source.bc"
    target = tmp_path / "target.bc"
    source.write_text(
        "[Boundary]\n"
        "    name = Node001\n"
        "    function = timeseries\n"
        "    quantity = time\n"
        "    unit = minutes since 2016-01-01 00:10:00\n"
        "    quantity = water_discharge\n"
        "    unit = m3/s\n"
        f"    5{separator}2.5\n"
        f"    10{separator}4.5\n",
        encoding="ascii",
    )
    model = FMModel()
    model.keyvalue = {"RefDate": "20160101", "TStop": "3600"}

    FMWriter(model).copy_and_update_boundaryconditions(source, target)

    assert target.read_text(encoding="ascii") == (
        "[forcing]\n"
        "    name = Node001\n"
        "    function = timeseries\n"
        "    quantity = time\n"
        "    unit = minutes since 2016-01-01 00:00:00\n"
        "    quantity = dischargebnd\n"
        "    unit = m3/s\n"
        "    0 2.5\n"
        "    15.0 2.5\n"
        "    20.0 4.5\n"
    )
