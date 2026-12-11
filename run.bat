@echo off
python -B -m unittest discover -s tests -v
if errorlevel 1 exit /b 1
python -B -m src.cli examples\spec_tests.json "%TEMP%\uvm_stage1.bin" --test
