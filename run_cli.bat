@echo off
if not exist samples mkdir samples
if not exist output mkdir output

echo Running Credit Card Statement Parser (module mode)...
REM Use module mode so Python recognizes the `src` package
python -m src.main --input .\samples --out .\output --export json csv