@echo off
setlocal EnableExtensions

echo ---------------------------------------------------
echo   SOBEK3 → DHYDRO1D Conversion Batch File
echo ---------------------------------------------------

rem === 1. Absolute path to this batch file's folder ===
set "SCRIPT_DIR=%~dp0"

rem === 2. Define paths relative to the batch file ===
set "PYTHON_SCRIPT=C:\Users\baltus\OneDrive - Stichting Deltares\Documents\openearthtools\Run.py"
set "INPUT_FILE=c:\Users\baltus\OneDrive - Stichting Deltares\Documents\821_dflowfm1d-rijn-j24_6-v1a1\Conversion\1D_pilot_model\HYRIDEM\sobek-rijn-j24_6-v1a1\dflow1d\Flow1D.md1d"
set "OUTPUT_DIR=c:\Users\baltus\OneDrive - Stichting Deltares\Documents\821_dflowfm1d-rijn-j24_6-v1a1\Conversion\1D_pilot_model\HYRIDEM\output_test_olof"

rem === 3. Python interpreter in environment ===
set "PYTHON_EXE=C:\Users\baltus\AppData\Local\miniconda3\envs\sbk_converter\python.exe"

echo Batch file location  : %SCRIPT_DIR%
echo Python script        : %PYTHON_SCRIPT%
echo Input file           : %INPUT_FILE%
echo Output directory     : %OUTPUT_DIR%
echo Using Python         : %PYTHON_EXE%
echo ---------------------------------------------------

rem === 4. Check if Python exists ===
if not exist "%PYTHON_EXE%" (
    echo [ERROR] Python environment not found:
    echo         %PYTHON_EXE%
    echo Aborting.
    pause
    exit /b 1
)

rem === 5. Check input file existence ===
if not exist "%INPUT_FILE%" (
    echo [ERROR] Input file not found:
    echo         %INPUT_FILE%
    echo Make sure it exists inside: %SCRIPT_DIR%input\
    pause
    exit /b 1
)

rem === 6. Create output folder ===
if not exist "%OUTPUT_DIR%" (
    echo Creating output directory...
    mkdir "%OUTPUT_DIR%"
)

rem === 7. Run the Python conversion ===
echo Running conversion...
"%PYTHON_EXE%" "%PYTHON_SCRIPT%" -i "%INPUT_FILE%" -o "%OUTPUT_DIR%"
set RESULT=%ERRORLEVEL%

echo ---------------------------------------------------
if %RESULT% neq 0 (
    echo [ERROR] Conversion script failed with exit code %RESULT%.
    pause
    exit /b %RESULT%
)

echo Conversion completed successfully!
echo Output is located here:
echo   %OUTPUT_DIR%
echo ---------------------------------------------------

pause
endlocal
exit /b 0