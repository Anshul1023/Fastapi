@echo off
REM One-click: upgrade DB + run all tests inside the container
powershell -ExecutionPolicy Bypass -NoLogo -NoProfile -File ".\scripts\dev1_check.ps1"
