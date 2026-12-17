@echo off
setlocal EnableExtensions EnableDelayedExpansion
chcp 65001 >nul 2>&1

rem ============================================================================
rem  DONANIM_KONTROLU.cmd  -  RTX3060 GPU Unlock Lab
rem  SALT OKUNUR sistem analizi. Hicbir ayar degistirmez, hicbir sey yazmaz
rem  (yalnizca results klasorune rapor dosyasi birakir).
rem
rem  Kullanim:  DONANIM_KONTROLU.cmd
rem             DONANIM_KONTROLU.cmd /hizli     (yalnizca ozet, rapor dosyasi yok)
rem
rem  Cikis kodlari:  0 = tamam    1 = PowerShell bulunamadi    2 = betik hatasi
rem ============================================================================

set "HERE=%~dp0"
if "%HERE:~-1%"=="\" set "HERE=%HERE:~0,-1%"
set "QUICK=0"
if /i "%~1"=="/hizli" set "QUICK=1"

title RTX3060 GPU Unlock Lab - Donanim Kontrolu (salt okunur)

echo.
echo ============================================================
echo   RTX3060 GPU UNLOCK LAB  -  DONANIM KONTROLU
echo   Bu arac SALT OKUNUR calisir.
echo   - Ayarlari degistirmez
echo   - Surucu / firmware yazmaz
echo   - Yeniden baslatmaz
echo   - Internetten indirme yapmaz
echo ============================================================
echo.

rem ---------------------------------------------------------------- PowerShell
set "PS=powershell"
where pwsh >nul 2>&1 && set "PS=pwsh"
"%PS%" -NoProfile -Command "exit 0" >nul 2>&1
if errorlevel 1 (
    echo [HATA] PowerShell calistirilamadi.
    exit /b 1
)
echo [OK] Kabuk: %PS%

rem ---------------------------------------------------------------- yonetici bilgisi
"%PS%" -NoProfile -Command "$a=([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator); if($a){'[OK] Yonetici yetkisi: VAR'}else{'[BILGI] Yonetici yetkisi: YOK - Secure Boot ve BitLocker ayrintilari sinirli okunur.'}"
if errorlevel 1 echo [BILGI] Yetki sorgusu yapilamadi.

rem ---------------------------------------------------------------- temel bilgiler
echo.
echo ---------------------- TEMEL BILGILER ----------------------
"%PS%" -NoProfile -Command ^
  "$os=Get-CimInstance Win32_OperatingSystem; $cs=Get-CimInstance Win32_ComputerSystem; $cpu=Get-CimInstance Win32_Processor | Select-Object -First 1; $bb=Get-CimInstance Win32_BaseBoard; $bios=Get-CimInstance Win32_BIOS;" ^
  "Write-Host ('Isletim sistemi : ' + $os.Caption + '  build ' + $os.BuildNumber);" ^
  "Write-Host ('Firmware        : ' + $env:firmware_type);" ^
  "Write-Host ('CPU             : ' + ($cpu.Name -replace '\s+',' '));" ^
  "Write-Host ('RAM             : ' + [math]::Round($cs.TotalPhysicalMemory/1GB,1) + ' GB');" ^
  "Write-Host ('Anakart         : ' + $bb.Manufacturer + ' ' + $bb.Product);" ^
  "Write-Host ('BIOS            : ' + $bios.SMBIOSBIOSVersion)"

rem ---------------------------------------------------------------- GPU
echo.
echo -------------------------- GPU -----------------------------
where nvidia-smi >nul 2>&1
if errorlevel 1 (
    echo [UYARI] nvidia-smi bulunamadi. NVIDIA surucusu kurulu degil olabilir.
) else (
    nvidia-smi --query-gpu=name,driver_version,vbios_version,pci.device_id,pci.sub_device_id,memory.total,power.limit,temperature.gpu,pcie.link.gen.current,pcie.link.width.current --format=csv
    echo.
    nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv
)

rem ---------------------------------------------------------------- guvenlik
echo.
echo --------------------- GUVENLIK DURUMU ----------------------
"%PS%" -NoProfile -Command ^
  "$sb=(Get-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Control\SecureBoot\State' -Name UEFISecureBootEnabled -ErrorAction SilentlyContinue).UEFISecureBootEnabled;" ^
  "if($null -ne $sb){ if($sb -eq 1){ Write-Host 'Secure Boot     : ACIK  (GPU Unlock icin kapatilmasi gerekir)' -ForegroundColor Yellow } else { Write-Host 'Secure Boot     : KAPALI' -ForegroundColor Green } } else { Write-Host 'Secure Boot     : okunamadi' };" ^
  "$t=(& tpmtool getdeviceinformation 2>&1 | Out-String);" ^
  "if($t -match 'TPM Present:\s*True'){ Write-Host ('TPM             : var, surum ' + [regex]::Match($t,'TPM Version:\s*(\S+)').Groups[1].Value) } else { Write-Host 'TPM             : yok / okunamadi' };" ^
  "$m=(& manage-bde -status C: 2>&1 | Out-String);" ^
  "if($m -match 'denied|Access is denied'){ Write-Host 'BitLocker       : dogrulanamadi (yonetici gerekli)' } elseif($m -match 'Fully Decrypted|Tamamen Sifresiz'){ Write-Host 'BitLocker       : kapali' -ForegroundColor Green } else { Write-Host 'BitLocker       : acik veya belirsiz - KURTARMA ANAHTARINI HAZIRLA' -ForegroundColor Yellow }"

rem ---------------------------------------------------------------- yazilim
echo.
echo -------------------- YAZILIM ENVANTERI ---------------------
"%PS%" -NoProfile -Command ^
  "$py=Get-Command python -ErrorAction SilentlyContinue;" ^
  "if($py){ Write-Host ('Python          : ' + (& python --version 2>&1)) } else { Write-Host 'Python          : yok' };" ^
  "$ol=Get-Command ollama -ErrorAction SilentlyContinue;" ^
  "if($ol){ Write-Host ('Ollama          : ' + (& ollama --version 2>&1)) } else { Write-Host 'Ollama          : yok' };" ^
  "$cuda=@(); if(Test-Path 'C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA'){ $cuda=Get-ChildItem 'C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA' -Directory | ForEach-Object { $_.Name } };" ^
  "if($cuda.Count){ Write-Host ('CUDA Toolkit    : ' + ($cuda -join ', ')) } else { Write-Host 'CUDA Toolkit    : kurulu degil' };" ^
  "$d=@(Get-ChildItem 'C:\Windows\System32' -Filter 'nvml.dll' -ErrorAction SilentlyContinue);" ^
  "if($d.Count){ Write-Host 'NVML (nvml.dll) : var' } else { Write-Host 'NVML (nvml.dll) : yok' }"

rem ---------------------------------------------------------------- tam rapor
echo.
if "%QUICK%"=="1" (
    echo [BILGI] /hizli modu: ayrintili rapor atlandi.
    goto :son
)
echo ------------------- AYRINTILI RAPOR ------------------------
"%PS%" -NoProfile -ExecutionPolicy Bypass -File "%HERE%\gpu_inventory.ps1"
if errorlevel 1 (
    echo.
    echo [HATA] gpu_inventory.ps1 calisirken hata verdi.
    exit /b 2
)

:son
echo.
echo ============================================================
echo   Kontrol tamamlandi. Hicbir ayar degistirilmedi.
echo   Ayrintili rapor: results klasoru
echo ============================================================
echo.
if "%NO_PAUSE%"=="" pause
endlocal
exit /b 0
