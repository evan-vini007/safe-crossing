@echo off
rem Safe Crossing: run the tests, then open the stop finder.
cd /d "%~dp0"
python -m unittest discover -s tests
start "" "web\index.html"
