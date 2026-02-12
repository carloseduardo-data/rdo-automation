@echo off
chcp 65001 >nul
title Extrair RDO
color 0B

cd "01. Src"
python extrair_rdo.py

pause