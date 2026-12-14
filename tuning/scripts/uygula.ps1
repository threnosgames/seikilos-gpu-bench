# seikilos / Threnos Games - phainou-uv-v2 + hoson-uv-v1 uygulama. YONETICI PowerShell.
# Fanlara dokunmaz. Once Profiles klasorunun yedegini alir, sonra Profile4'u kopyalar ve
# oturum acilisinda Profile4'u yukleyen bir gorev kurar.
# Kullanim: .\uygula.ps1 -Kaynak <afterburner_profil.py cikti klasoru>
param([Parameter(Mandatory)][string]$Kaynak,
      [string]$AB = 'C:\Program Files (x86)\MSI Afterburner')
$yedek = Join-Path $PSScriptRoot ("ab_yedek_" + (Get-Date -Format yyyyMMdd_HHmmss))
New-Item -ItemType Directory -Force $yedek | Out-Null
Copy-Item "$AB\Profiles\*.cfg" $yedek -Force                      # geri_al.ps1 bu klasoru kullanir
Get-Process MSIAfterburner -ErrorAction SilentlyContinue | Stop-Process -Force; Start-Sleep 2
Copy-Item (Join-Path $Kaynak 'VEN_10DE*.cfg') "$AB\Profiles\" -Force
$act = New-ScheduledTaskAction -Execute "$AB\MSIAfterburner.exe" -Argument '-Profile4 -m'
$trg = New-ScheduledTaskTrigger -AtLogOn; $trg.Delay = 'PT40S'
$pr  = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -RunLevel Highest
Register-ScheduledTask -TaskName 'seikilos Afterburner Profile4' -Action $act -Trigger $trg -Principal $pr `
  -Settings (New-ScheduledTaskSettingsSet -ExecutionTimeLimit 0) -Force | Out-Null
Start-Process "$AB\MSIAfterburner.exe" -ArgumentList '-Profile4','-m'; Start-Sleep 12
nvidia-smi --query-gpu=index,name,power.limit,fan.speed --format=csv
"Yedek: $yedek"
