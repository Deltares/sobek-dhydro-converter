import importlib

import pytest


@pytest.mark.unit
@pytest.mark.parametrize(
    "module_name",
    ["sobek_dhydro_converter", "sobek_dhydro_converter.cli"],
)
def test_module_imports(module_name):
    assert importlib.import_module(module_name).__name__ == module_name
