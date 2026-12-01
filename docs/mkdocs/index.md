# SOBEK3 to D-Flow FM converter

After installation, convert a SOBEK3 model with:

```shell
sobek3-convert -i path/to/Flow1D.md1d -o path/to/output
```

The output directory is created if needed. Conversion progress is written to
the console and to `sobek3_to_dflowfm.log` in the output directory.

Add `--generate-2d-grid` to enable 2D grid generation, which is disabled by default:

```shell
sobek3-convert -i path/to/Flow1D.md1d -o path/to/output --generate-2d-grid
```