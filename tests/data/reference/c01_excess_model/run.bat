@echo off

rem User input
set "dimrset_folder=p:\d-hydro\dimrset\latest"

rem Execute the simulation
call "%dimrset_folder%\x64\bin\run_dimr.bat" dimr_config.xml

rem Keep the window open after execution
pause