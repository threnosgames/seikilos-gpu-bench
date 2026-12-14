# seikilos / Threnos Games - geri alma (rollback). YONETICI PowerShell.
# Afterburner profillerini uygula.ps1'in aldigi yedekten geri koyar, guc sinirlarini fabrika
# degerine dondurur (phainou 350 W, hoson 170 W) ve acilis gorevini siler.
# Kullanim: .\geri_al.ps1 -Yedek <ab_yedek_... klasoru>
param([Parameter(Mandatory)][string]$Yedek,
      [string]$AB = 'C:\Program Files (x86)\MSI Afterburner')
Get-Process MSIAfterburner -ErrorAction SilentlyContinue | Stop-Process -Force; Start-Sleep 2
Copy-Item (Join-Path $Yedek '*.cfg') "$AB\Profiles\" -Force
nvidia-smi -i 0 -pl 350; nvidia-smi -i 0 -rgc
nvidia-smi -i 1 -pl 170; nvidia-smi -i 1 -rgc
Unregister-ScheduledTask -TaskName 'seikilos Afterburner Profile4' -Confirm:$false -ErrorAction SilentlyContinue
nvidia-smi --query-gpu=index,name,power.limit --format=csv
