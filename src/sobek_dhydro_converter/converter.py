import os

from sobek_dhydro_converter.reader_sobek3.converter import Sobek32FMConverter
from sobek_dhydro_converter.reader_sobek3.reader import Sobek3Reader
from sobek_dhydro_converter.writer_dflowfm.fm_writer import FMWriter


def sobek3_2_fm_converter(input_file, output_dir, generate_2d_grid):
    sobek3_to_dflowfm_converter_version = "1.3"
    reader = Sobek3Reader()
    sobek3_model = reader.read_all(input_file)
    converter = Sobek32FMConverter()
    fm_model = converter.convert_to_fm_model(sobek3_model, generate_2d_grid)
    writer = FMWriter(fm_model)
    writer.write_all(
        os.path.dirname(input_file), output_dir, sobek3_to_dflowfm_converter_version
    )
