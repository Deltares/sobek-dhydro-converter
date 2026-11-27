import os
import shutil
import subprocess
import sysconfig
from pathlib import Path

import pytest

from sobek_dhydro_converter.converter import sobek3_2_fm_converter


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


@pytest.mark.e2e
class TestSobek3ToDflowfmConversion:
    @pytest.fixture
    def model_copy(self, tmp_path: Path, input_files_dir: Path) -> Path:
        model = tmp_path / "input"
        shutil.copytree(input_files_dir / "c01_excess_model", model)
        return model

    def test_sobek3_to_dflowfm_end_to_end(
        self, model_copy: Path, tmp_path: Path, input_files_dir: Path
    ):
        output = tmp_path / "output"
        output.mkdir()
        reference = input_files_dir.parent / "reference" / "c01_excess_model"

        sobek3_2_fm_converter(
            model_copy / "Flow1D.md1d", output, generate_2d_grid=False
        )

        assert_matches_reference(output, reference)

    def test_installed_cli_end_to_end(
        self, model_copy: Path, tmp_path: Path, input_files_dir: Path
    ):
        output = tmp_path / "output"
        executable = shutil.which("sobek3-convert", path=sysconfig.get_path("scripts"))
        assert executable, "sobek3-convert is not installed in the test environment"
        env = os.environ.copy()
        env.pop("PYTHONPATH", None)
        subprocess.run(
            [executable, "-i", str(model_copy / "Flow1D.md1d"), "-o", str(output)],
            cwd=tmp_path,
            env=env,
            check=True,
            capture_output=True,
            text=True,
        )

        assert_matches_reference(
            output,
            input_files_dir.parent / "reference" / "c01_excess_model",
            extra_files={"sobek3_to_dflowfm.log"},
        )
        assert "Finished" in (output / "sobek3_to_dflowfm.log").read_text()
