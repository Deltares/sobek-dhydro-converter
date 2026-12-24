import os
import shutil
import subprocess
import sysconfig
from pathlib import Path

import pytest

from sobek_dhydro_converter.converter import sobek3_2_fm_converter
from tests.utils import assert_matches_reference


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

    @pytest.fixture
    def executable(self) -> str:
        executable = shutil.which("sobek3-convert", path=sysconfig.get_path("scripts"))
        assert executable, "sobek3-convert is not installed in the test environment"
        return executable

    def test_installed_cli_end_to_end_without_2d_grid(
        self, executable: str, model_copy: Path, tmp_path: Path, input_files_dir: Path
    ):
        """Test generate_2d_grid=False by omitting the --generate-2d-grid flag."""
        output = tmp_path / "output"

        result = subprocess.run(
            [executable, "-i", str(model_copy / "Flow1D.md1d"), "-o", str(output)],
            cwd=tmp_path,
            check=True,
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, result.stderr
        assert_matches_reference(
            output,
            input_files_dir.parent / "reference" / "c01_excess_model",
            extra_files={"sobek3_to_dflowfm.log"},
        )

    @pytest.mark.parametrize("input_kind", ["missing", "directory"])
    @pytest.mark.parametrize("existing_output", [False, True])
    def test_invalid_input_leaves_output_untouched(
        self, executable: str, tmp_path: Path, input_kind: str, existing_output: bool
    ):
        source = tmp_path / "model.md1d"
        if input_kind == "directory":
            source.mkdir()
        output = tmp_path / "output"
        log = output / "sobek3_to_dflowfm.log"
        if existing_output:
            output.mkdir()
            log.write_text("previous run")

        result = subprocess.run(
            [executable, "-i", source.name, "-o", output.name],
            cwd=tmp_path,
            capture_output=True,
            text=True,
        )

        assert result.returncode == 2
        assert source.name in result.stderr
        assert "Traceback" not in result.stderr
        if existing_output:
            assert list(output.iterdir()) == [log]
            assert log.read_text() == "previous run"
        else:
            assert not output.exists()
