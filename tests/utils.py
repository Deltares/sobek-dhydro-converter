from pathlib import Path

import netCDF4
import numpy as np


def assert_attributes_equal(actual, expected, context: str) -> None:
    actual_names = set(actual.ncattrs()) - {"history"}
    expected_names = set(expected.ncattrs()) - {"history"}
    assert actual_names == expected_names, f"{context}: attribute names"
    for name in sorted(expected_names):
        np.testing.assert_array_equal(
            actual.getncattr(name),
            expected.getncattr(name),
            err_msg=f"{context}: attribute {name!r}",
            strict=True,
        )


def assert_netcdf_equal(actual: Path, expected: Path) -> None:
    """Compare NetCDF structure, raw data and attributes, ignoring only history."""
    with netCDF4.Dataset(actual) as actual_nc, netCDF4.Dataset(expected) as expected_nc:
        assert actual_nc.dimensions.keys() == expected_nc.dimensions.keys(), (
            f"{actual.name}: dimension names"
        )
        for name in expected_nc.dimensions:
            assert len(actual_nc.dimensions[name]) == len(expected_nc.dimensions[name]), (
                f"{actual.name}: dimension {name!r} size"
            )

        assert actual_nc.variables.keys() == expected_nc.variables.keys(), (
            f"{actual.name}: variable names"
        )
        assert_attributes_equal(actual_nc, expected_nc, f"{actual.name}: global")

        # Compare stored values, including fill values, without decoding or scaling.
        actual_nc.set_auto_maskandscale(False)
        expected_nc.set_auto_maskandscale(False)
        actual_nc.set_auto_chartostring(False)
        expected_nc.set_auto_chartostring(False)
        for name, expected_var in expected_nc.variables.items():
            actual_var = actual_nc.variables[name]
            context = f"{actual.name}: variable {name!r}"
            assert actual_var.dtype == expected_var.dtype, f"{context}: dtype"
            assert actual_var.dimensions == expected_var.dimensions, (
                f"{context}: dimensions"
            )
            assert_attributes_equal(actual_var, expected_var, context)
            np.testing.assert_array_equal(
                actual_var[...],
                expected_var[...],
                err_msg=f"{context}: data",
                strict=True,
            )

def assert_matches_reference(output: Path, reference: Path, extra_files=()):
    reference_files = {file.name for file in reference.iterdir() if file.is_file()}
    assert reference_files
    assert {file.name for file in output.iterdir() if file.is_file()} == (
        reference_files | set(extra_files)
    )

    for name in sorted(reference_files):
        actual = output / name
        expected = reference / name
        if actual.suffix == ".nc":
            assert_netcdf_equal(actual, expected)
        else:
            actual_lines = actual.read_bytes().splitlines()
            expected_lines = expected.read_bytes().splitlines()
            if name == "Flow1D.mdu":
                assert actual_lines[0].startswith(b"# Generated on ")
                assert expected_lines[0].startswith(b"# Generated on ")
                actual_lines[0] = expected_lines[0]
            elif name == "dimr_config.xml":
                actual_lines = [
                    b"<creationDate>" if b"<creationDate>" in line else line
                    for line in actual_lines
                ]
                expected_lines = [
                    b"<creationDate>" if b"<creationDate>" in line else line
                    for line in expected_lines
                ]
            assert actual_lines == expected_lines, name