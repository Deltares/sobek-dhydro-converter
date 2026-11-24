import importlib

import pytest


@pytest.mark.unit
def test_module_imports(src_dir):
    module_names = {
        "sobek_dhydro_converter",
        "sobek_dhydro_converter.cli",
        *(
            "src." + ".".join(module_path.relative_to(src_dir).with_suffix("").parts)
            for module_path in src_dir.rglob("*.py")
            if module_path.name != "__init__.py"
        ),
    }

    for module_name in sorted(module_names):
        assert importlib.import_module(module_name).__name__ == module_name
