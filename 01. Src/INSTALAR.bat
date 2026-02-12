@echo off
chcp 65001 >nul
title Preparação do Ambiente - Scripts RDO
color 0A

echo ========================================
echo   PREPARANDO AMBIENTE...
echo ========================================
echo.
echo 📦 Instalando bibliotecas necessárias...
echo.

python -m pip install --upgrade pip
python -m pip install requests pandas openpyxl

echo.
echo ========================================
echo ✅ AMBIENTE PREPARADO COM SUCESSO!
echo ========================================
echo.
echo Agora use os arquivos BAT para rodar os scripts:
echo   - GERAR_RELATORIOS.bat
echo   - CONSOLIDAR_RELATORIOS.bat
echo.
pause