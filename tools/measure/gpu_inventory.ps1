<#
.SYNOPSIS
  RTX3060 GPU Unlock Lab - salt-okunur ayrintili GPU/Windows envanter raporu.

.DESCRIPTION
  HICBIR SEY YAZMAZ, HICBIR AYARI DEGISTIRMEZ, HICBIR SURUCU YUKLEMEZ.
  Yalnizca mevcut durumu okur ve raporlar.

  Toplananlar : isletim sistemi, CPU, RAM, anakart, BIOS, GPU kimligi (PCI ID +
                subsystem + VBIOS), surucu, guc limiti, sicaklik, PCIe link, Secure
                Boot, TPM, BitLocker, CUDA/cuBLAS/NVML varligi, Ollama/ComfyUI/
                Python/PyTorch durumu.
  Toplanmayan : seri numaralari, TPM/kurtarma anahtarlari, API anahtarlari, hesap
                bilgileri. Seri numaralari maskelenir.

.PARAMETER OutDir
  Rapor klasoru. Varsayilan: betigin yanindaki "results" klasoru.

.PARAMETER JsonOnly
  Konsola ozet basmaz; yalnizca JSON ve Markdown dosyasi yazar.

.EXAMPLE
  powershell -NoProfile -ExecutionPolicy Bypass -File .\gpu_inventory.ps1
#>
[CmdletBinding()]
param(
    [string]$OutDir,
    [switch]$JsonOnly
)

$ErrorActionPreference = 'Continue'
$ProgressPreference    = 'SilentlyContinue'

if (-not $OutDir) {
    $scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
    $OutDir = Join-Path $scriptDir 'results'
}
if (-not (Test-Path -LiteralPath $OutDir)) {
    New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
}

$stamp  = Get-Date -Format 'yyyyMMdd-HHmmss'
$report = [ordered]@{}
$report['meta'] = [ordered]@{
    tool               = 'gpu_inventory.ps1'
    lab                = 'RTX3060 GPU Unlock Lab'
    script_version     = '1.0.0'
    generated_at       = (Get-Date).ToString('s')
    generated_at_local = (Get-Date).ToString('yyyy-MM-dd HH:mm:ss')
    read_only          = $true
    host               = $env:COMPUTERNAME
}

function Test-Admin {
    try {
        $id = [Security.Principal.WindowsIdentity]::GetCurrent()
        $pr = New-Object Security.Principal.WindowsPrincipal($id)
        return $pr.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    } catch { return $false }
}

function Format-Mask([string]$s) {
    if ([string]::IsNullOrWhiteSpace($s)) { return '(yok)' }
    $s = $s.Trim()
    if ($s.Length -le 6) { return '***' }
    return $s.Substring(0,3) + ('*' * ($s.Length - 4)) + $s.Substring($s.Length - 1, 1)
}

function Get-Safe {
    param([scriptblock]$Block, $Fallback = $null)
    try { return (& $Block) } catch { return $Fallback }
}

$isAdmin = Test-Admin
$report['meta']['is_admin'] = $isAdmin

# ---------------------------------------------- isletim sistemi / CPU / RAM / anakart
$os = Get-CimInstance Win32_OperatingSystem -ErrorAction SilentlyContinue
$cs = Get-CimInstance Win32_ComputerSystem  -ErrorAction SilentlyContinue
$report['os'] = [ordered]@{
    caption       = $os.Caption
    version       = $os.Version
    build         = $os.BuildNumber
    architecture  = $os.OSArchitecture
    install_date  = if ($os.InstallDate)    { $os.InstallDate.ToString('yyyy-MM-dd') } else { $null }
    last_boot     = if ($os.LastBootUpTime) { $os.LastBootUpTime.ToString('yyyy-MM-dd HH:mm:ss') } else { $null }
    uptime_hours  = if ($os.LastBootUpTime) { [math]::Round(((Get-Date) - $os.LastBootUpTime).TotalHours, 2) } else { $null }
    firmware_type = $env:firmware_type
    bootup_state  = $cs.BootupState
    powershell    = $PSVersionTable.PSVersion.ToString()
    system_type   = $cs.SystemType
}

$cpu = Get-CimInstance Win32_Processor -ErrorAction SilentlyContinue | Select-Object -First 1
$report['cpu'] = [ordered]@{
    name                = if ($cpu) { ($cpu.Name -replace '\s+',' ').Trim() } else { $null }
    cores               = $cpu.NumberOfCores
    threads             = $cpu.NumberOfLogicalProcessors
    max_clock_mhz       = $cpu.MaxClockSpeed
    l3_cache_kb         = $cpu.L3CacheSize
    virtual_in_firmware = $cpu.VirtualizationFirmwareEnabled
}

$dimms = @(Get-CimInstance Win32_PhysicalMemory -ErrorAction SilentlyContinue)
$report['memory'] = [ordered]@{
    total_gb = if ($cs) { [math]::Round($cs.TotalPhysicalMemory / 1GB, 1) } else { $null }
    modules  = @($dimms | ForEach-Object {
        [ordered]@{
            capacity_gb  = [math]::Round($_.Capacity / 1GB, 0)
            speed_mts    = $_.Speed
            manufacturer = $_.Manufacturer
            part_number  = $_.PartNumber
        }
    })
}

$bb   = Get-CimInstance Win32_BaseBoard -ErrorAction SilentlyContinue
$bios = Get-CimInstance Win32_BIOS      -ErrorAction SilentlyContinue
$report['motherboard'] = [ordered]@{
    manufacturer      = $bb.Manufacturer
    product           = $bb.Product
    version           = $bb.Version
    serial_masked     = Format-Mask $bb.SerialNumber
    bios_vendor       = $bios.Manufacturer
    bios_version      = $bios.SMBIOSBIOSVersion
    bios_release_date = if ($bios.ReleaseDate) { $bios.ReleaseDate.ToString('yyyy-MM-dd') } else { $null }
    uefi              = ($env:firmware_type -eq 'UEFI')
}

$gpus = @(Get-CimInstance Win32_VideoController -ErrorAction SilentlyContinue)
$report['gpu_wmi'] = @($gpus | ForEach-Object {
    [ordered]@{
        name           = $_.Name
        driver_version = $_.DriverVersion
        driver_date    = if ($_.DriverDate) { $_.DriverDate.ToString('yyyy-MM-dd') } else { $null }
        pnp_device_id  = $_.PNPDeviceID
        status         = $_.Status
        note           = 'AdapterRAM 32-bit isaretli oldugu icin 4 GB uzerinde yanlis raporlar; gercek VRAM icin nvidia-smi kullan.'
    }
})

# ---------------------------------------------- GPU (nvidia-smi)
# Sorgulanacak alanlar. Surucu surumune gore bazi alanlar gecersiz olabilir
# (ornegin 'clock.sm' yerine 'clocks.current.sm'). Bu yuzden once toplu sorgu
# denenir, basarisiz olursa alanlar tek tek sorgulanip yalnizca gecerli olanlar
# rapora alinir. Boylece script hicbir surucude bos rapor uretmez.
$fieldList = @(
    'index','name','uuid','pci.bus_id','pci.device_id','pci.sub_device_id',
    'vbios_version','driver_version','memory.total','memory.used','memory.free',
    'temperature.gpu','temperature.memory','temperature.limit',
    'power.draw','power.limit','power.min_limit','power.max_limit','power.default_limit',
    'enforced.power.limit','power.draw.average',
    'clocks.current.sm','clocks.current.memory','clocks.current.graphics',
    'clocks.max.sm','clocks.max.memory','clocks.default.sm',
    'pstate','utilization.gpu','utilization.memory',
    'pcie.link.gen.current','pcie.link.gen.max','pcie.link.gen.gpucurrent','pcie.link.gen.gpumax',
    'pcie.link.width.current','pcie.link.width.max',
    'compute_mode','persistence_mode','display_active','display_mode',
    'accounting.mode','ecc.mode.current','mig.mode.current','gpu_operation_mode.current'
)

$smiOk   = $false
$smiData = [ordered]@{}
$smiErrors = @()

$smiCmd = Get-Command nvidia-smi -ErrorAction SilentlyContinue
if ($smiCmd) {
    $smiOk = $true
    $joined = ($fieldList -join ',')
    $batch = Get-Safe { (& nvidia-smi --query-gpu=$joined --format=csv,noheader,nounits 2>&1 | Out-String) } $null
    $batchOk = ($batch -and ($batch -notmatch 'is not a valid field') -and ($batch.Trim().Length -gt 0))

    if ($batchOk) {
        $vals  = @(($batch.Trim() -split ',') | ForEach-Object { $_.Trim() })
        for ($i = 0; $i -lt $fieldList.Count -and $i -lt $vals.Count; $i++) {
            $smiData[$fieldList[$i]] = $vals[$i]
        }
    } else {
        foreach ($f in $fieldList) {
            $one = Get-Safe { (& nvidia-smi --query-gpu=$f --format=csv,noheader,nounits 2>&1 | Out-String) } $null
            if ($one -and ($one -notmatch 'is not a valid field') -and ($one.Trim().Length -gt 0)) {
                $smiData[$f] = $one.Trim()
            } else {
                $smiErrors += $f
            }
        }
        if ($smiData.Count -eq 0) { $smiData['error'] = 'nvidia-smi alanlari okunamadi' }
    }
} else {
    $smiData['error'] = 'nvidia-smi bulunamadi'
}
$report['gpu_nvidia_smi']           = $smiData
$report['gpu_nvidia_smi_available'] = $smiOk

# ---------------------------------------------- PCI kimligi cozumleme
$pci = [ordered]@{}
if ($smiData['pci.device_id'] -match '0x([0-9A-Fa-f]{4})([0-9A-Fa-f]{4})') {
    $pci['device_id'] = '0x' + $matches[1].ToUpper()
    $pci['vendor_id'] = '0x' + $matches[2].ToUpper()
    $pci['short']     = $matches[2].ToUpper() + ':' + $matches[1].ToUpper()
}
if ($smiData['pci.sub_device_id'] -match '0x([0-9A-Fa-f]{4})([0-9A-Fa-f]{4})') {
    $pci['subsystem_device'] = '0x' + $matches[1].ToUpper()
    $pci['subsystem_vendor'] = '0x' + $matches[2].ToUpper()
    $pci['subsystem']        = $matches[2].ToUpper() + ':' + $matches[1].ToUpper()
}
if (-not $pci['device_id']) {
    foreach ($g in $gpus) {
        if ($g.PNPDeviceID -match 'VEN_([0-9A-Fa-f]{4})&DEV_([0-9A-Fa-f]{4})&SUBSYS_([0-9A-Fa-f]{8})') {
            $pci['vendor_id']        = '0x' + $matches[1].ToUpper()
            $pci['device_id']        = '0x' + $matches[2].ToUpper()
            $pci['short']            = $matches[1].ToUpper() + ':' + $matches[2].ToUpper()
            $subsysRaw               = $matches[3].ToUpper()
            $pci['subsystem_device'] = '0x' + $subsysRaw.Substring(0,4)
            $pci['subsystem_vendor'] = '0x' + $subsysRaw.Substring(4,4)
            $pci['subsystem']        = $subsysRaw.Substring(4,4) + ':' + $subsysRaw.Substring(0,4)
            break
        }
    }
}

$dieMap = @{
    '0x2203' = 'GA102 (RTX 3090 Ti)'
    '0x2204' = 'GA102 (RTX 3090)'
    '0x2206' = 'GA102 (RTX 3080 10GB)'
    '0x220A' = 'GA102 (RTX 3080 12GB)'
    '0x2482' = 'GA104 (RTX 3070 Ti)'
    '0x2484' = 'GA104 (RTX 3070)'
    '0x2486' = 'GA104 (RTX 3060 Ti)'
    '0x2487' = 'GA104 (RTX 3060 12GB, GA104 varyanti)'
    '0x2503' = 'GA106 (RTX 3060 12GB)'
    '0x2504' = 'GA106 (RTX 3060 12GB)'
    '0x2507' = 'GA106 (RTX 3050)'
    '0x2544' = 'GA106 (RTX 3050)'
    '0x2582' = 'GA107'
    '0x25A0' = 'GA107'
}
$pci['die_guess']    = if ($pci['device_id'] -and $dieMap.ContainsKey($pci['device_id'])) { $dieMap[$pci['device_id']] } else { 'bilinmiyor / tabloda yok' }
$pci['ga10x_family'] = if ($pci['die_guess'] -match 'GA10[23467]') { $true } else { $false }
$report['gpu_pci'] = $pci

# ---------------------------------------------- Secure Boot / TPM / BitLocker
$sec = [ordered]@{}
$sbReg = Get-Safe { (Get-ItemProperty -Path 'HKLM:\SYSTEM\CurrentControlSet\Control\SecureBoot\State' -Name UEFISecureBootEnabled -ErrorAction Stop).UEFISecureBootEnabled }
$sec['secure_boot_enabled'] = if ($null -ne $sbReg) { [bool]$sbReg } else { $null }
$sec['secure_boot_kaynak']  = 'HKLM SecureBoot State kayit defteri'
if ($isAdmin) {
    $sec['confirm_securebootuefi'] = Get-Safe { (Confirm-SecureBootUEFI -ErrorAction Stop) } 'hata'
} else {
    $sec['confirm_securebootuefi'] = 'atlandi (yonetici yetkisi yok)'
}
$sec['firmware_uefi'] = ($env:firmware_type -eq 'UEFI')

$tpmText = Get-Safe { (& tpmtool getdeviceinformation 2>&1 | Out-String) } $null
if ($tpmText) {
    $sec['tpm_present']     = if ($tpmText -match 'TPM Present:\s*True') { $true } else { $false }
    $sec['tpm_version']     = Get-Safe { [regex]::Match($tpmText,'TPM Version:\s*(\S+)').Groups[1].Value } $null
    $sec['tpm_initialized'] = if ($tpmText -match 'Is Initialized:\s*True') { $true } else { $false }
    $sec['bitlocker_pcr7']  = Get-Safe { [regex]::Match($tpmText,'Bitlocker PCR7 Binding State:\s*(.+)').Groups[1].Value.Trim() } $null
} else {
    $sec['tpm_present'] = 'okunamadi'
}

$bl = $null
if ($isAdmin) {
    $bl = Get-Safe {
        Get-CimInstance -Namespace 'root\cimv2\security\microsoftvolumeencryption' -ClassName Win32_EncryptableVolume -ErrorAction Stop |
            ForEach-Object { [ordered]@{ drive = $_.DriveLetter; protection = $_.ProtectionStatus; conversion = $_.ConversionStatus } }
    } $null
}
if ($null -eq $bl) {
    $mgr = Get-Safe { (& manage-bde -status C: 2>&1 | Out-String) } $null
    if ($mgr -and ($mgr -match 'denied|Access is denied')) {
        $sec['bitlocker_status'] = 'DOGRULANAMADI - yonetici yetkisi gerekli'
        $sec['bitlocker_note']   = 'Yukseltilmis PowerShell: manage-bde -status C:'
    } elseif ($mgr -and ($mgr -match 'Conversion Status|Donusturme Durumu')) {
        $sec['bitlocker_status'] = if ($mgr -match 'Fully Decrypted|Tamamen Sifresiz') { 'kapali (tamamen sifresiz)' } else { 'acik veya kismi sifreli' }
    } else {
        $sec['bitlocker_status'] = 'DOGRULANAMADI - yonetici yetkisi gerekli'
    }
} else {
    $sec['bitlocker_volumes'] = $bl
    $sec['bitlocker_status']  = 'okundu'
}
$report['security'] = $sec

# ---------------------------------------------- yazilim envanteri
$sw = [ordered]@{}

$py = Get-Command python -ErrorAction SilentlyContinue
$sw['python'] = if ($py) {
    [ordered]@{ path = $py.Source; version = (Get-Safe { (& python --version 2>&1 | Out-String).Trim() } $null) }
} else { 'yok' }

$sw['python_packages'] = [ordered]@{}
if ($py) {
    $pipOut = Get-Safe { (& python -m pip list --format=freeze 2>&1 | Out-String) } ''
    foreach ($pkg in @('torch','numpy','triton','transformers','diffusers','onnxruntime-gpu','pynvml','cupy','pycuda')) {
        $m = [regex]::Match($pipOut, "(?im)^$([regex]::Escape($pkg))==(\S+)")
        if ($m.Success) { $sw['python_packages'][$pkg] = $m.Groups[1].Value }
    }
}

$cuda = @()
if (Test-Path -LiteralPath 'C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA') {
    $cuda = @(Get-ChildItem -LiteralPath 'C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA' -Directory -ErrorAction SilentlyContinue | ForEach-Object { $_.Name })
}
$sw['cuda_toolkit_versions'] = $cuda
$sw['nvcc'] = if (Get-Command nvcc -ErrorAction SilentlyContinue) { (Get-Command nvcc).Source } else { 'PATH te yok' }

$dllHits = [ordered]@{}
$searchRoots = @(
    'C:\Windows\System32',
    'C:\Program Files\NVIDIA Corporation',
    (Join-Path $env:LOCALAPPDATA 'Programs\Ollama'),
    (Join-Path $env:LOCALAPPDATA 'Programs\Python\Python312')
) | Where-Object { $_ -and (Test-Path -LiteralPath $_) }

foreach ($name in @('cublas64_*.dll','cublasLt64_*.dll','cudart64_*.dll','nvml.dll')) {
    $found = @()
    foreach ($root in $searchRoots) {
        $found += @(Get-ChildItem -LiteralPath $root -Recurse -Depth 4 -Filter $name -File -ErrorAction SilentlyContinue | ForEach-Object { $_.FullName })
    }
    $dllHits[$name] = $found
}
$sw['cuda_dlls'] = $dllHits

$ol = Get-Command ollama -ErrorAction SilentlyContinue
$sw['ollama'] = if ($ol) {
    [ordered]@{
        path    = $ol.Source
        version = (Get-Safe { (& ollama --version 2>&1 | Out-String).Trim() } $null)
        api_up  = (Get-Safe { (Invoke-WebRequest -Uri 'http://127.0.0.1:11434/api/tags' -TimeoutSec 3 -UseBasicParsing).StatusCode -eq 200 } $false)
    }
} else { 'yok' }

$comfy = @()
foreach ($root in @('C:\','D:\')) {
    $comfy += @(Get-ChildItem -LiteralPath $root -Directory -Filter 'ComfyUI*' -Depth 3 -ErrorAction SilentlyContinue | ForEach-Object { $_.FullName })
}
$sw['comfyui_paths'] = $comfy
$report['software'] = $sw

# ---------------------------------------------- GPU Unlock profil karsilastirmasi
# Kaynaklar: sources_and_risks.md
$knownProfiles = @(
    [ordered]@{ kaynak='impacifist/Windows-GPU-UNLOCK (Profile 4)'; die='GA104'; device='0x2487'; subsystem='0x10DE:0x1530'; vbios='94.04.71.00.87'; not='ASUS B660-PLUS D4 / i5-12600KF' }
    [ordered]@{ kaynak='impacifist/Windows-GPU-UNLOCK (Profile 5)'; die='GA106'; device='0x2504'; subsystem='0x1458:0x4096'; vbios='94.06.2f.40.73'; not='Gigabyte H610M H / i5-14400' }
    [ordered]@{ kaynak='yuksew/gpu-unlock-uefi (ga106_2504)';     die='GA106'; device='0x2504'; subsystem='0x10DE:0x1536'; vbios='(PROM hash gate)'; not='RTX 3060 12GB referans profil' }
    [ordered]@{ kaynak='Siselea/rtx30-unlock-windows-toolkit';     die='GA104'; device='0x2487'; subsystem='0x7377:0x2000'; vbios='94.04.71.40.0F'; not='toolkit referans makinesi' }
    [ordered]@{ kaynak='craftingmod/rtx30-unlock';                 die='GA102'; device='0x2203'; subsystem='0x7377:0x2000'; vbios='94.02.A0.00.08'; not='Colorful RTX 3090 Ti' }
)

$localDev   = $pci['device_id']
$localSub   = if ($pci['subsystem_vendor'] -and $pci['subsystem_device']) { $pci['subsystem_vendor'] + ':' + $pci['subsystem_device'] } else { $null }
$localVbios = $smiData['vbios_version']

$profileRows = @()
foreach ($p in $knownProfiles) {
    $devMatch = ($localDev   -and ($p.device -eq $localDev))
    $subMatch = ($localSub   -and ($p.subsystem -eq $localSub))
    $vbMatch  = ($localVbios -and ($p.vbios -eq $localVbios))
    $profileRows += [ordered]@{
        kaynak           = $p.kaynak
        die              = $p.die
        device           = $p.device
        subsystem        = $p.subsystem
        vbios            = $p.vbios
        not              = $p.not
        device_eslesiyor = $devMatch
        subsys_eslesiyor = $subMatch
        vbios_eslesiyor  = $vbMatch
        tam_eslesme      = ($devMatch -and $subMatch -and $vbMatch)
    }
}
$report['gpu_unlock_profiles'] = [ordered]@{
    local_device      = $localDev
    local_subsystem   = $localSub
    local_vbios       = $localVbios
    known_profiles    = $profileRows
    exact_match_found = (@($profileRows | Where-Object { $_.tam_eslesme }).Count -gt 0)
}

# ---------------------------------------------- karar ozeti
$decision = [ordered]@{}
$decision['gpu_ga10x_ailesi']             = $pci['ga10x_family']
$decision['uefi_boot']                    = ($env:firmware_type -eq 'UEFI')
$decision['secure_boot_kapali']           = ($sec['secure_boot_enabled'] -eq $false)
$decision['igpu_var']                     = (@($gpus | Where-Object { $_.Name -match 'Intel|Radeon|UHD|Iris' }).Count -gt 0)
$decision['yayinlanmis_profil_eslesmesi'] = $report['gpu_unlock_profiles']['exact_match_found']

$blockers = @()
if (-not $pci['ga10x_family'])             { $blockers += 'GPU GA10x ailesinden degil - bu unlock yontemi uygulanamaz.' }
if ($sec['secure_boot_enabled'] -eq $true) { $blockers += 'Secure Boot ACIK. Unlock calismasi icin kapatilmasi gerekir (geri donusu var; kullanici onayi gerekir).' }
if ($env:firmware_type -ne 'UEFI')         { $blockers += 'Sistem UEFI modunda degil.' }
if (-not $report['gpu_unlock_profiles']['exact_match_found']) { $blockers += 'Bu kart icin yayinlanmis dogrulanmis board profili YOK (subsystem/VBIOS eslesmiyor). Kendi PROFILE.BIN olusturulmali.' }
if (-not $smiOk)                           { $blockers += 'nvidia-smi bulunamadi - GPU verileri eksik.' }
$decision['engeller'] = $blockers
$report['decision']   = $decision

# ---------------------------------------------- yaz
$jsonPath = Join-Path $OutDir ("gpu_inventory_{0}.json" -f $stamp)
$mdPath   = Join-Path $OutDir ("gpu_inventory_{0}.md"   -f $stamp)
$report['meta']['output_json'] = $jsonPath
$report['meta']['output_md']   = $mdPath

try   { ($report | ConvertTo-Json -Depth 12) | Set-Content -LiteralPath $jsonPath -Encoding UTF8 }
catch { Write-Warning ("JSON yazilamadi: {0}" -f $_.Exception.Message) }

$md = New-Object System.Text.StringBuilder
function Add-Md([string]$line) { [void]$md.AppendLine($line) }

Add-Md '# GPU / Windows Envanter Raporu'
Add-Md ''
Add-Md ('- Uretim zamani: {0}' -f $report.meta.generated_at_local)
Add-Md ('- Makine: {0}' -f $report.meta.host)
Add-Md ('- Yonetici yetkisi: {0}' -f $report.meta.is_admin)
Add-Md '- Salt okunur: evet (hicbir ayar degistirilmedi)'
Add-Md ''
Add-Md '## Isletim sistemi'
Add-Md ''
Add-Md '| Alan | Deger |'
Add-Md '|---|---|'
foreach ($k in $report.os.Keys) { Add-Md ('| {0} | {1} |' -f $k, $report.os[$k]) }
Add-Md ''
Add-Md '## CPU'
Add-Md ''
Add-Md '| Alan | Deger |'
Add-Md '|---|---|'
foreach ($k in $report.cpu.Keys) { Add-Md ('| {0} | {1} |' -f $k, $report.cpu[$k]) }
Add-Md ''
Add-Md '## Bellek'
Add-Md ''
Add-Md ('- Toplam: {0} GB' -f $report.memory.total_gb)
foreach ($m in $report.memory.modules) {
    Add-Md ('  - {0} GB, {1} MT/s, {2} {3}' -f $m.capacity_gb, $m.speed_mts, $m.manufacturer, $m.part_number)
}
Add-Md ''
Add-Md '## Anakart / BIOS'
Add-Md ''
Add-Md '| Alan | Deger |'
Add-Md '|---|---|'
foreach ($k in $report.motherboard.Keys) { Add-Md ('| {0} | {1} |' -f $k, $report.motherboard[$k]) }
Add-Md ''
Add-Md '## GPU (nvidia-smi)'
Add-Md ''
if ($smiOk) {
    Add-Md '| Alan | Deger |'
    Add-Md '|---|---|'
    foreach ($k in $smiData.Keys) { Add-Md ('| {0} | {1} |' -f $k, $smiData[$k]) }
} else {
    Add-Md '_nvidia-smi bulunamadi; GPU verileri eksik._'
}
Add-Md ''
Add-Md '## GPU PCI kimligi'
Add-Md ''
Add-Md '| Alan | Deger |'
Add-Md '|---|---|'
foreach ($k in $pci.Keys) { Add-Md ('| {0} | {1} |' -f $k, $pci[$k]) }
Add-Md ''
Add-Md '## Guvenlik durumu'
Add-Md ''
Add-Md '| Alan | Deger |'
Add-Md '|---|---|'
foreach ($k in $sec.Keys) {
    if ($k -eq 'bitlocker_volumes') { continue }
    Add-Md ('| {0} | {1} |' -f $k, $sec[$k])
}
Add-Md ''
Add-Md '## Yazilim envanteri'
Add-Md ''
Add-Md ('- Python: {0}' -f $(if ($sw.python -is [System.Collections.IDictionary]) { $sw.python.version } else { 'yok' }))
Add-Md ('- CUDA Toolkit: {0}' -f $(if ($cuda.Count) { $cuda -join ', ' } else { 'kurulu degil' }))
Add-Md ('- nvcc: {0}' -f $sw.nvcc)
foreach ($k in $sw.python_packages.Keys) { Add-Md ('- Python paketi {0}: {1}' -f $k, $sw.python_packages[$k]) }
foreach ($k in $sw.cuda_dlls.Keys) {
    $v = @($sw.cuda_dlls[$k])
    Add-Md ('- {0}: {1}' -f $k, $(if ($v.Count) { ($v -join ' ; ') } else { 'bulunamadi' }))
}
Add-Md ('- Ollama: {0}' -f $(if ($sw.ollama -is [System.Collections.IDictionary]) { '{0} (API erisilebilir: {1})' -f $sw.ollama.version, $sw.ollama.api_up } else { 'yok' }))
Add-Md ('- ComfyUI: {0}' -f $(if ($comfy.Count) { $comfy -join ' ; ' } else { 'bulunamadi' }))
Add-Md ''
Add-Md '## GPU Unlock profilleri ile karsilastirma'
Add-Md ''
Add-Md ('Yerel: device {0}, subsystem {1}, VBIOS {2}' -f $localDev, $localSub, $localVbios)
Add-Md ''
Add-Md '| Kaynak | Die | Device | Subsystem | VBIOS | Device? | Subsys? | VBIOS? | Tam eslesme |'
Add-Md '|---|---|---|---|---|---|---|---|---|'
foreach ($r in $profileRows) {
    $d1 = if ($r.device_eslesiyor) { 'evet' } else { 'hayir' }
    $d2 = if ($r.subsys_eslesiyor) { 'evet' } else { 'hayir' }
    $d3 = if ($r.vbios_eslesiyor)  { 'evet' } else { 'hayir' }
    $d4 = if ($r.tam_eslesme)      { 'EVET' } else { 'hayir' }
    Add-Md ('| {0} | {1} | {2} | {3} | {4} | {5} | {6} | {7} | {8} |' -f $r.kaynak, $r.die, $r.device, $r.subsystem, $r.vbios, $d1, $d2, $d3, $d4)
}
Add-Md ''
Add-Md '## Karar ozeti'
Add-Md ''
foreach ($k in $decision.Keys) {
    if ($k -eq 'engeller') { continue }
    Add-Md ('- {0}: {1}' -f $k, $decision[$k])
}
Add-Md ''
Add-Md '### Engeller'
Add-Md ''
if ($blockers.Count) { foreach ($b in $blockers) { Add-Md ('- {0}' -f $b) } }
else { Add-Md '- Yok.' }

try   { $md.ToString() | Set-Content -LiteralPath $mdPath -Encoding UTF8 }
catch { Write-Warning ("Markdown yazilamadi: {0}" -f $_.Exception.Message) }

if (-not $JsonOnly) {
    Write-Host ''
    Write-Host '=============== GPU / WINDOWS ENVANTERI ===============' -ForegroundColor Cyan
    Write-Host ('GPU            : {0}' -f $smiData['name'])
    Write-Host ('PCI            : {0}  subsystem {1}' -f $localDev, $localSub)
    Write-Host ('VBIOS          : {0}' -f $localVbios)
    Write-Host ('Surucu         : {0}' -f $smiData['driver_version'])
    Write-Host ('VRAM           : {0} MiB' -f $smiData['memory.total'])
    Write-Host ('Guc limiti     : {0} W (min {1} / max {2})' -f $smiData['power.limit'], $smiData['power.min_limit'], $smiData['power.max_limit'])
    Write-Host ('Sicaklik       : {0} C' -f $smiData['temperature.gpu'])
    Write-Host ('PCIe link      : Gen{0} x{1}' -f $smiData['pcie.link.gen.current'], $smiData['pcie.link.width.current'])
    Write-Host ('Die tahmini    : {0}' -f $pci['die_guess'])
    Write-Host ('Secure Boot    : {0}' -f $(if ($sec['secure_boot_enabled'] -eq $true) { 'ACIK' } elseif ($sec['secure_boot_enabled'] -eq $false) { 'kapali' } else { 'bilinmiyor' }))
    Write-Host ('BitLocker      : {0}' -f $sec['bitlocker_status'])
    Write-Host ('UEFI           : {0}' -f $env:firmware_type)
    Write-Host ('Profil eslesme : {0}' -f $(if ($report.gpu_unlock_profiles.exact_match_found) { 'VAR' } else { 'YOK - kendi profilin gerekli' }))
    Write-Host '-------------------------------------------------------'
    Write-Host ('JSON : {0}' -f $jsonPath)
    Write-Host ('MD   : {0}' -f $mdPath)
    Write-Host '=======================================================' -ForegroundColor Cyan
    Write-Host ''
}

Write-Output ('GPU={0}' -f $smiData['name'])
Write-Output ('DEVICE={0}' -f $localDev)
Write-Output ('SUBSYSTEM={0}' -f $localSub)
Write-Output ('VBIOS={0}' -f $localVbios)
Write-Output ('SECUREBOOT={0}' -f $sec['secure_boot_enabled'])
Write-Output ('PROFILE_MATCH={0}' -f $report.gpu_unlock_profiles.exact_match_found)
Write-Output ('JSON={0}' -f $jsonPath)
