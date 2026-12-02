from pathlib import Path

import pytest


@pytest.fixture
def src_dir() -> Path:
    return Path(__file__).resolve().parents[1] / "src"

@pytest.fixture
def input_files_dir() -> Path:
    return Path(__file__).resolve().parent / "data" / "input"