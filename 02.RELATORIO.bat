@echo off
chcp 65001 >nul
title Gerar Relatório Consolidado
color 0B

cd "01. Src"
python resumo_rdo.py

pause