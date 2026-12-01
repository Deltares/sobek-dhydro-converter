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
