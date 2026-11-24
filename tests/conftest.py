import pytest
from pathlib import Path


@pytest.fixture
def input_files_dir() -> Path:
    return Path("tests/data/input")