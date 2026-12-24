import argparse
import logging
from pathlib import Path

from sobek_dhydro_converter.converter import sobek3_2_fm_converter


def main():
    parser = argparse.ArgumentParser(
        description="Conversion script for SOBEK3 to D-Flow FM models."
    )
    parser.add_argument(
        "--inputfile",
        "-i",
        required=True,
        type=Path,
        dest="input_file",
        help="Filename including path to the SOBEK3 md1d file",
    )
    parser.add_argument(
        "--outputdir",
        "-o",
        required=True,
        type=Path,
        dest="output_dir",
        help="Directory where the resulting D-Flow FM model will be placed",
    )
    parser.add_argument(
        "--generate-2d-grid",
        action="store_true",
        help="Generate a 2D grid (disabled by default)",
    )
    args = parser.parse_args()
    input_file = args.input_file.resolve()
    if not input_file.is_file():
        parser.error(f"expected an existing input file: {args.input_file}")

    output_dir = args.output_dir.resolve()
    output_dir.mkdir(exist_ok=True, parents=True)

    logging.basicConfig(
        level=logging.DEBUG,
        format="%(asctime)s %(name)-12s %(levelname)-8s %(message)s",
        datefmt="%m-%d %H:%M",
        filename=output_dir / "sobek3_to_dflowfm.log",
        filemode="w",
    )
    console = logging.StreamHandler()
    console.setLevel(logging.INFO)
    console.setFormatter(logging.Formatter("%(name)-12s: %(levelname)-8s %(message)s"))
    logging.getLogger().addHandler(console)

    logging.info("Converting from Sobek3 to D-Flow FM: %s", input_file.name)
    sobek3_2_fm_converter(
        input_file,
        output_dir,
        generate_2d_grid=args.generate_2d_grid
    )
    logging.info("Finished")


if __name__ == "__main__":
    main()
