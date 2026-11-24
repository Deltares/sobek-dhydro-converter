from pathlib import Path

def s3_convert_dimr(path_s3, path_fm=None):
    """
    Convert a SOBEK3 dimr file to a D-Flow FM compatible dimr_config.xml version.
    
    Parameters
    ----------
    path_s3 : str or Path
        Path to the SOBEK3 dimr text file.
    path_fm : str or Path, optional
        Output path. Defaults to <same folder>/dimr_config.xml
    """

    path_s3 = Path(path_s3)

    # Default output file
    if path_fm is None:
        path_fm = path_s3.parent / "dimr_config.xml"
    else:
        path_fm = Path(path_fm)

    # ----- READ -----
    with open(path_s3, "r", encoding="utf-8") as f:
        dimr_s3 = f.readlines()

    dimr_fm = []

    # ----- MODIFY -----
    for line in dimr_s3:
        new_line = line

        replacements = {
            'http://schemas.deltares.nl/dimr':
                'http://schemas.deltares.nl/dimrConfig',

            'http://schemas.deltares.nl/dimr http://content.oss.deltares.nl/schemas/dimr-1.2.xsd':
                'http://schemas.deltares.nl/dimrConfig http://content.oss.deltares.nl/schemas/d_hydro-1.00.xsd',

            '&lt;fileVersion&gt;1.2&lt;/fileVersion&gt;':
                '&lt;fileVersion&gt;1.0&lt;/fileVersion&gt;',

            '&lt;library&gt;cf_dll&lt;/library&gt;':
                '&lt;library&gt;dflowfm&lt;/library&gt;',

            '&lt;workingDir&gt;dflow1d&lt;/workingDir&gt;':
                '&lt;workingDir&gt;dflowfm&lt;/workingDir&gt;',

            '.md1d': '.mdu',

            'structure_crest_level': 'CrestLevel',
            'structure_crest_width': 'CrestWidth',

            'flow1d_to_rtc': 'flowfm_to_rtc',
            'rtc_to_flow1d': 'rtc_to_flowfm',
            'structure_setpoint': 'capacity'
        }

        # Apply generic replacements
        for old, new in replacements.items():
            new_line = new_line.replace(old, new)

        # Special case: only when key is present
        if "structure_gate_lower_edge_level" in new_line:
            new_line = new_line.replace("weirs", "generalstructures")
            new_line = new_line.replace("structure_gate_lower_edge_level",
                                        "gateLowerEdgeLevel")

        dimr_fm.append(new_line)

    # ----- WRITE -----
    with open(path_fm, "w", encoding="utf-8") as f:
        f.writelines(dimr_fm)

    print(f"dimr file exported at: {path_fm}")
    
s3_convert_dimr(r"c:\Users\luchtenb\projecten_local_files\HYRIDEM\dimr_config_sobek.xml")    
