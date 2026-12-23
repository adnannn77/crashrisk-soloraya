@echo off
title Menjalankan CrashRisk Solo Raya
echo ===================================================================
echo               CRASHRISK - SISTEM ANALISIS KECELAKAAN
echo                  Universitas Duta Bangsa Surakarta
echo ===================================================================
echo.
echo [1/2] Menjalankan Backend API (FastAPI - Port 8000)...
start "CrashRisk Backend (Port 8000)" cmd /k "cd /d D:\Project\crashrisk\backend && python -m uvicorn main:app --reload --port 8000"

timeout /t 2 /nobreak >nul

echo [2/2] Menjalankan Frontend Web (SvelteKit - Port 5173)...
start "CrashRisk Frontend (Port 5173)" cmd /k "cd /d D:\Project\crashrisk\frontend && npm.cmd run dev"

echo.
echo ===================================================================
echo Server backend dan frontend berhasil dipicu!
echo Aplikasi dapat diakses melalui browser pada alamat:
echo -> http://localhost:5173
echo.
echo Tekan tombol sembarang jika ingin menutup jendela peluncur ini.
echo (Jendela backend dan frontend akan tetap berjalan di latar belakang)
echo ===================================================================
pause >nul
