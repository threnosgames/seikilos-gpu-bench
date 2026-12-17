# seikilos / Threnos Games - iki kart GEMM olcumu (kilit acik ya da stok acilis).
# Protokol: isinma 30 tur -> 30 tur -> 300 tur, 4096^3, 5 isinma. Kart: CUDA_DEVICE_ORDER=PCI_BUS_ID +
# CUDA_VISIBLE_DEVICES; telemetri: SEIKILOS_NVML_INDEX. Her JSON 'python -m seikilos validate --strict' ile denetlenir.
# Kullanim: .\iki-kart-olcum.ps1 -Durum unlock -Python <python.exe> -DllDir <cublas64_12.dll klasoru> -Repo <seikilos klasoru>
param([string]$Durum = 'unlock', [Parameter(Mandatory)][string]$Python, [Parameter(Mandatory)][string]$DllDir,
      [Parameter(Mandatory)][string]$Repo,
      [object[]]$Kartlar = @(@{ i = 0; ad = '3090'; kod = 'phainou' }, @{ i = 1; ad = '3060'; kod = 'hoson' }))
$ErrorActionPreference = 'Continue'
$kok = $PSScriptRoot; $log = Join-Path $kok 'akis.txt'
function Y($s) { $t = "$(Get-Date -Format HH:mm:ss) $s"; $t; Add-Content -LiteralPath $log -Value $t -Encoding utf8 }
$bench = Join-Path $kok 'benchmark_baseline.py'
$yollar = @('fp16_fp32acc', 'bf16_fp32acc', 'tf32', 'fp16_fp16acc', 'fp32')
try {
  Y "=== iki kart olcumu basladi (durum=$Durum) ==="
  foreach ($p in $Python, $bench, (Join-Path $DllDir 'cublas64_12.dll')) { if (-not (Test-Path -LiteralPath $p)) { throw "eksik: $p" } }
  $env:CUDA_DEVICE_ORDER = 'PCI_BUS_ID'; $env:PYTHONPATH = $Repo
  foreach ($k in $Kartlar) {
    $etiket = "$Durum-$($k.kod)-ikikart"
    $out = Join-Path $kok $k.kod; $isin = Join-Path $out 'isinma'
    New-Item -ItemType Directory -Force $isin | Out-Null
    $env:CUDA_VISIBLE_DEVICES = "$($k.i)"; $env:SEIKILOS_NVML_INDEX = "$($k.i)"
    $once = @(Get-ChildItem -LiteralPath $out -Filter '*.json' -File | ForEach-Object Name)
    foreach ($kos in @(@(30, $isin, "$etiket-isinma"), @(30, $out, $etiket), @(300, $out, $etiket))) {
      Y "--- kart $($k.i) ($($k.kod)): $($kos[2]) $($kos[0]) tur"
      $o = & $Python $bench --size 4096 --iters $kos[0] --warmup 5 --paths $yollar --label $kos[2] --out-dir $kos[1] --dll-dir $DllDir 2>&1
      $o | Where-Object { "$_" -match 'TFLOPS|GECERSIZ|HATA|UYARI|JSON yazildi' } | ForEach-Object { Y "    $_" }
      if ($LASTEXITCODE -ne 0) { throw "olcum basarisiz ($($kos[2])): cikis $LASTEXITCODE" }
    }
    $yeni = @(Get-ChildItem -LiteralPath $out -Filter '*.json' -File | Where-Object { $once -notcontains $_.Name } | Sort-Object Name)
    foreach ($f in $yeni) {
      $j = Get-Content $f.FullName -Raw | ConvertFrom-Json
      $smi = $j.environment.nvidia_smi.gpu.name; $nv = $j.environment.nvml.gpu_adi
      if ($smi -notlike "*$($k.ad)*" -or $nv -notlike "*$($k.ad)*") { throw "KART KARISTI: $($f.Name) smi=$smi nvml=$nv beklenen=$($k.ad)" }
      & $Python -m seikilos validate --strict --max-tflops 285 $f.FullName 2>&1 | Out-Null
      Y "    validate cikis=$LASTEXITCODE kart=$smi tur=$($j.protocol.iters) $($f.Name) sha256=$((Get-FileHash $f.FullName -Algorithm SHA256).Hash.ToLower())"
    }
  }
  Y "=== BITTI ==="
} catch { Y "HATA: $($_.Exception.Message)"; Y "=== BITTI (HATA) ===" }
