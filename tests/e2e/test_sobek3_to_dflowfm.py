import shutil
from pathlib import Path

import pytest

from src.run_converter import sobek3_2_fm_converter


@pytest.mark.e2e
class TestSobek3ToDflowfmConversion:
    @pytest.fixture
    def model_copy(self, tmp_path: Path, input_files_dir: Path) -> Path:
        model = tmp_path / "input"
        shutil.copytree(input_files_dir / "e2e", model)
        return model

    def test_sobek3_to_dflowfm_end_to_end(
        self, model_copy: Path, tmp_path: Path, input_files_dir: Path
    ):
        output = tmp_path / "output"
        output.mkdir()
        reference = input_files_dir.parent / "reference" / "e2e"

        sobek3_2_fm_converter(
            model_copy / "Flow1D.md1d", output, generate_2d_grid=False
        )

        reference_files = {file.name for file in reference.iterdir() if file.is_file()}
        assert reference_files
        assert {file.name for file in output.iterdir() if file.is_file()} == reference_files

        for name in sorted(reference_files):
            actual = output / name
            expected = reference / name
            if actual.suffix == ".nc":
                assert actual.is_file()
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
