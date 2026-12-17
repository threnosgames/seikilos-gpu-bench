<!-- seikilos · Threnos Games -->
```
ᛊ ᛖ ᛁ ᚲ ᛁ ᛚ ᛟ ᛊ   ░▒▓  s e i k i l o s  ▓▒░   Threnos Games
ᚠ ᚨ ᛁ ᚾ ░ 1 0 1 1 ░ ᚺ ᛟ ᛊ ᛟ ░ ⚡ ♨ ≋ ◴ ▓ ⟁ ↺ ⌬ ░ ᚢ ᚡ ░ 0 1 1 0 ░ ᛗ
░ ᛞ ░ ᚲ ░ 0 ░ ᛁ ░ ⟁ ░ 1 ░ ᚨ ░ ◴ ░ ᛏ ░ 0 ░ ≋ ░ ᛒ ░ 1 ░ ♨ ░ ᚷ ░ 0 ░ ⚡
```

# ᛊᛖᛁᚲᛁᛚᛟᛊ ░ seikilos

**Threnos Games** · iki düğümlü GPU ayar ve kanıt deposu · *two-node GPU tuning & evidence repo*

[![ci](https://github.com/threnosgames/seikilos/actions/workflows/ci.yml/badge.svg)](https://github.com/threnosgames/seikilos/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9%20%7C%203.11%20%7C%203.12-blue)](pyproject.toml)

> Eski adı `gpuqa`. Eski adres buraya yönlenir. · *Formerly `gpuqa`; the old URL redirects here.*

**ᛚ Dil · Language · 语言 · Язык:** Türkçe (bu sayfa) · [English](README.en.md) · [简体中文](README.zh-CN.md) · [Русский](README.ru.md)

## ⌬ Sembol haritası · Symbol map

| Sembol | Anlam | Meaning |
|:---:|---|---|
| ᛊᛖᛁᚲᛁᛚᛟᛊ | depo: seikilos | repository |
| ᚠᚨᛁᚾᛟᚢ | düğüm **phainou** | node **phainou** |
| ᚺᛟᛊᛟᚾ | düğüm **hoson** | node **hoson** |
| ᚢᚡ | undervolt (uv) | undervolt (uv) |
| ⚡ | güç sınırı / çekilen güç (W) | power limit / draw (W) |
| ♨ | sıcaklık (°C) | temperature (°C) |
| ≋ | fan | fan |
| ◴ | çekirdek saati (MHz) | core clock (MHz) |
| ▓ | yük (FurMark, oyun, GEMM) | load (FurMark, game, GEMM) |
| ⟁ | V/F eğrisi | V/F curve |
| ↺ | geri alma | rollback |
| ᚢ | kilit açma (unlock) | unlock |
| ᛊ | özellik | property |
| ᛚ | dil | language |
| ✓ | doğrulandı | verified |
| ⊘ | içermez | not included |
| ⚠ | uyarı | warning |
| § | lisans / sorumluluk | license / liability |
| ⌬ | ölçüm / kanıt | measurement / evidence |

## ᛗ Düğümler · Nodes

| Kod | Rün | Kart (düz yazı) | Yuva | Not |
|---|---|---|---|---|
| `phainou` | ᚠᚨᛁᚾᛟᚢ | Zotac NVIDIA GeForce RTX 3090 Trinity (GA102, 24 GB) | PCIe 3.0 x16 | büyük düğüm · *large node* |
| `hoson` | ᚺᛟᛊᛟᚾ | MSI NVIDIA GeForce RTX 3060 (GA106, 12 GB) | PCIe 3.0 x4 (yonga seti) | küçük düğüm · *small node* |

Adlandırma kuralı · *Naming rule:* `<düğüm>-<iş>-v<sürüm>`, hep küçük harf ve tire.
Örnek: `phainou-uv-v2`. Rünle: `ᚠᚨᛁᚾᛟᚢ·ᚢᚡ·ᛁᛁ` (sürüm, çizgi sayısıyla). Bütün adlar Seikilos şarkısının ilk dizesinden gelir: **Ὅσον ζῇς, φαίνου** (*hoson zēs, phainou*),
"yaşadıkça parla". **phainou** ("parla") büyük düğüm, **hoson** ("yaşadıkça") küçük düğümdür.

### ᛊ Köken · Origin

**Seikilos Yazıtı**, Aydın'da (antik Tralleis) bulunmuş bir mezar taşıdır. Üzerinde notalarıyla
birlikte günümüze tam olarak ulaşmış en eski şarkı yazılıdır (yaklaşık MS 1. yüzyıl). Şarkı kısaca "yaşadığın
sürece parla, hayat kısa" der. Depo adı oradan gelir: ölçülen, kayda geçen ve yaşayan bir düzen.
*The Seikilos epitaph, found near Tralles (Aydın, Türkiye), carries the oldest complete surviving
song with its musical notation (c. 1st century AD). The repository is named after it.*

## ᚢ Tensor kilidini açma · Unlock (`unlock/`)

Ampere kartlarda (GA102, GA106) FP16/BF16/TF32 girdili ve **FP32 biriktirmeli** Tensor yolları
fabrikada yarı hıza sınırlıdır. Açık kaynaklı **nv-uefi-unlocker** (GPL-2.0) bu sınırı açılışta,
Windows başlamadan önce bir UEFI uygulamasıyla kaldırır. Bu depo o aracı **içermez**. Burada
Threnos Games'in iki kartta yaptığı uygulamanın yöntemi, ölçüm araçları ve kanıtları var.

| ᛊ | ᚠᚨᛁᚾᛟᚢ phainou · RTX 3090 | ᚺᛟᛊᛟᚾ hoson · RTX 3060 |
|---|---|---|
| ⌬ Yonga | GA102 | GA106 |
| ᚢ Araç sürümü | nv-uefi-unlocker v2.2.1 | v2.1.11 (Ekim), v2.2.1 (iki kart, Aralık) |
| ▓ fp16_fp32acc | 69,42 → 118,79 TF (×1,71) | 25,83 → 44,81 TF (×1,73) |
| ▓ bf16_fp32acc | 69,35 → 129,48 TF (×1,87) | 25,57 → 49,37 TF (×1,93) |
| ▓ tf32 | 33,79 → 65,31 TF (×1,93) | 12,26 → 25,08 TF (×2,05) |
| ⟁ Kontrol yolları | ×0,99 / ×1,06 (düz) | ×1,01 / ×1,02 (düz) |
| ✓ Hüküm | ayırt edici: EVET | ayırt edici: EVET |

**Nasıl uygulandı (özet):**
1. ⌬ `unlock/tools/DONANIM_KONTROLU.cmd` ile salt-okunur donanım raporu alınır (Secure Boot, BitLocker, GPU kimliği).
2. ▓ `unlock/tools/benchmark_baseline.py` ile **stok** GEMM ölçümü yapılır (cuBLAS, 4096³, 300 tur).
3. ᚢ Resmî nv-uefi-unlocker sürümü bir USB belleğe, resmî belgesine göre hazırlanır. Kart açılışta USB'den onaylanır, sonra Windows açılır.
4. ▓ Aynı betik aynı protokolle yeniden çalışır. İki kart için `unlock/tools/iki-kart-olcum.ps1` kullanılır.
5. ✓ `python -m seikilos compare` stok ile kilitsiz ölçümü karşılaştırır. Kontrol yolları düz kalmazsa sonuç geçersiz sayılır.

**Bilinmesi gerekenler:**
- ↺ **Kalıcı değildir.** VBIOS'a ya da flash belleğe yazılmaz. Her soğuk açılışta yeniden yapılır. USB'siz açılış ya da uyku (S3) kartı stoka döndürür. Geri dönüş: bilgisayarı kapat, aç.
- ⚠ Kazanç **yalnız FP32 biriktirmeli Tensor işlerinde** görülür (bazı yapay zekâ ve hesap yükleri). Oyunlarda kazanç **yoktur**.
- ⚠ Açılışı USB'siz otomatik yapma denemesinde bir kez `VIDEO_TDR_FAILURE (0x116)` çökmesi görüldü. Bu yüzden önerilen yol **elle, USB'den açılış**tır.
- ⊘ Depoda NVIDIA firmware dosyaları, unlocker ikili dosyaları ve makineye özel açılış yedekleri **yoktur** ve eklenmeyecektir. Araçları yalnız resmî kaynaktan indir.
- § Kendi riskinle uygula. Kart üreticinin garanti koşullarını kontrol et.

## ᚢᚡ Ayar profilleri · Tuning profiles (`tuning/`)

| Profil | Düğüm | ⟁ Eğri | ⚡ Güç | ≋ Fan | Durum |
|---|---|---|---|---|---|
| `phainou-uv-v2` | ᚠᚨᛁᚾᛟᚢ | stok eğri +105 MHz, **875 mV'ta 1800 MHz** tavan | %91 = 318,5 W | dokunulmaz (FanControl) | ✅ kalıcı, 14 Ara 2026 |
| `hoson-uv-v1` | ᚺᛟᛊᛟᚾ | stok eğri +100 MHz, 1800 MHz tavan (~950 mV) | %88 = 149,6 W | dokunulmaz (FanControl) | ✅ kalıcı, 14 Ara 2026 |

- `tuning/profiles/*.cfg`: MSI Afterburner `[Profile4]` bölümü. Fan alanları **boş**: Afterburner fana dokunmaz, fanları FanControl yönetir.
- `tuning/profiles/*_vf.csv`: aynı eğrinin okunur hâli (mV, taban MHz, ofset, hedef MHz).
- `tuning/scripts/afterburner_profil.py`: eğriyi kartın kendi `[Defaults]` eğrisinden üretir.
- `tuning/scripts/uygula.ps1` / `geri_al.ps1`: yönetici PowerShell. ↺ geri alma kartları fabrika gücüne ve kayıtlı yedek profillere döndürür.

> ⚠ Her kart farklıdır. Bu eğriler **bu iki kart** için ölçüldü. Başka kartta önce kısa FurMark ile kararlılığı ve ♨ sıcaklığı kontrol et. Sorumluluk kullanıcıdadır.

## ⌬ Ölçümler · Measurements (14 Ara 2026)

▓ FurMark 2 (Vulkan, 1900×1000) ve ▓ GTA oyun içi. ◴ ⚡ ♨ değerleri yük altındaki **son 60 saniyenin** ortalamasıdır; ♨max tüm koşunun en yükseğidir. Ham CSV'ler `tuning/measurements/raw/`, özet `tuning/measurements/summary.csv`.

| Düğüm | Ayar | ▓ Yük | ♨max | ♨ son | ⚡ W | ◴ MHz | FurMark FPS |
|---|---|---|---:|---:|---:|---:|---:|
| ᚠᚨᛁᚾᛟᚢ | stok 350 W | FurMark, soğuk başlangıç | 75 | 73.8 | 349 | 1535 | 202 |
| ᚠᚨᛁᚾᛟᚢ | v1 eğri 350 W (hatalı eğri) | FurMark 3 dk | 71 | 70.1 | 349 | 1385 | 186 |
| ᚠᚨᛁᚾᛟᚢ | v2 eğri 350 W | FurMark 3 dk | 72 | 70.5 | 349 | 1590 | 201 |
| ᚠᚨᛁᚾᛟᚢ | **phainou-uv-v2** (320 W adımı) | FurMark 3 dk | 69 | 69.0 | 319 | 1409 | **197** |
| ᚠᚨᛁᚾᛟᚢ | v0 nvidia-smi 280 W + 1800 tavan | FurMark | 58 | 58.0 | 280 | 1138 | — |
| ᚠᚨᛁᚾᛟᚢ | **phainou-uv-v2** | GTA oyun içi 5 dk | 54 | 51.9 | 193 | 1785 | — |
| ᚠᚨᛁᚾᛟᚢ | **phainou-uv-v2** | GTA oyun içi 5 dk (2. koşu) | 55 | 51.3 | 186 | 1795 | — |
| ᚺᛟᛊᛟᚾ | stok 170 W | FurMark, soğuk başlangıç | 67 | 67.0 | 170 | 1520 | —* |
| ᚺᛟᛊᛟᚾ | **hoson-uv-v1** (150 W) | FurMark 3 dk | 57 | 56.1 | 150 | 1501 | **111** |
| ᚺᛟᛊᛟᚾ | v1 eğri 160 W | FurMark 3 dk | 61 | 60.8 | 160 | 1551 | — |
| ᚺᛟᛊᛟᚾ | v1 eğri 170 W | FurMark 3 dk | 64 | 64.0 | 170 | 1594 | 117 |
| ᚺᛟᛊᛟᚾ | v0 nvidia-smi 150 W + 1800 tavan | FurMark | 57 | 56.7 | 150 | 1423 | — |

\* Fabrika 170 W FurMark skor ekranı kayıtlı değil; karşılaştırma v1 eğri 170 W (117 FPS) ile.

Özet · *Summary:*
- ᚠᚨᛁᚾᛟᚢ: `phainou-uv-v2` fabrikaya göre **−%2,5 FPS**, **−30 W**, **−5 °C** (FurMark). Gerçek oyunda kart ~190 W'ta, ◴ 1785–1800 MHz tavanında, ♨ 55 °C altında kalır.
- ᚺᛟᛊᛟᚾ: `hoson-uv-v1` 170 W'a göre **−%5 FPS**, **−20 W**, **−7 °C**.
- v1 eğrisi hatalıydı (850 mV altı −250 MHz): güç sınırlı yükte stoktan düşük saat verdi. v2 bunu kartın stok eğrisinden üreterek düzeltti.
- ≋ İki kartta da fanlar ayar boyunca değişmedi (FanControl profil özeti ölçüm öncesi ve sonrası aynı).

---

# ⌬ GEMM kanıt denetçisi · GEMM evidence auditor (`seikilos` Python paketi)

## ▓ Neden var

Bir hızlanma iddiasını doğrulamak için üç şey gerekir:

1. **Aritmetik doğru mu?** TFLOPS = FLOP / süre. Bu hesap dosyada yanlış yazılmış olabilir.
2. **Değer fiziksel olarak mümkün mü?** Bir RTX 3060 ~51 TFLOPS Tensor tepesine sahiptir;
   dosyada 1396 TFLOPS yazıyorsa o ölçüm bozuktur ve sessizce yayına girebilir.
3. **Etki ayırt edici mi?** Gerçek bir unlock yalnız FP32-biriktirmeli Tensor yollarını
   hızlandırır; **kontrol yolları düz kalmalıdır**. Saat artışı veya ölçüm gürültüsü ise
   beş yolu birlikte kaydırır. Kontroller düz kalmıyorsa iddia zayıftır.

seikilos bu üç kontrolü otomatikleştirir ve her sayıyı hangi dosyadan aldığını gösterir.

## ⚙ Kurulum

    python -m pip install -e .

Python 3.9+ yeterli. Harici paket gerekmez.

## ▓ Kullanım

### 1. Bir ölçüm dosyasını denetle

    python -m seikilos validate fixtures/stock.json

Temiz dosya için çıkış kodu **0**, sorun bulursa **1**. Aritmetik uyuşmazlığı, fiziksel olarak
imkânsız TFLOPS ve zayıf NVML örneklemesi ayrı ayrı raporlanır.

### 2. TFLOPS'u sıfırdan hesapla

    python -m seikilos recompute fixtures/unlocked.json

    yol               rol              ms   JSON TF  yeniden TF     fark
    fp16_fp32acc      primary       3.067     44.81       44.81   +0.002
    fp16_fp16acc      control       2.829     48.58       48.58   +0.002

### 3. Stok ve unlock koşumlarını karşılaştır

    python -m seikilos compare --stok fixtures/stock.json --unlock fixtures/unlocked.json

Markdown rapor üretir: yol bazında oranlar, kontrol gruplarının durumu, "ayırt edici mi"
hükmü ve uyaranlar (ortam farkı, farklı boot vb.).

Birden fazla unlock koşumu verilebilir:

    python -m seikilos compare --stok fixtures/stock.json --unlock fixtures/unlocked.json --unlock fixtures/unlocked.json

JSON çıktısı için: `--json-out sonuc.json`

## ⟁ Kontrol grubu mantığı

| Yol türü | Örnek | Unlock'tan beklenen |
|---|---|---|
| `primary` (FP32 biriktirmeli) | fp16_fp32acc, bf16_fp32acc, tf32 | **belirgin artış** |
| `control` | fp16_fp16acc, fp32 | **düz kalmalı** |

`discriminates()` fonksiyonu şu hükmü verir: *tüm primary yolları en az 1.3× yükselmiş VE
tüm kontrol yolları ±%10 içinde düz kalmış*. Aksi halde "ayırt edici değil" der.

Bu, "GPU saatim arttı" veya "ölçüm gürültüsü" açıklamalarını dışlar.

## ⌬ JSON şeması

`schema/benchmark.schema.json` (JSON Schema 2020-12). Zorunlu üst düzey alanlar:
`provenance`, `tool`, `tool_version`, `label`, `timestamp`, `protocol`, `results`.

Her `results[]` kaydı: `ad`, `rol` (`primary`/`control`), `flop`, `sure_ms.medyan`,
`tflops.medyan`.

`provenance` alanı `measured` / `fixture` / `simulated` olabilir. **Gerçek raporlarda yalnız
`measured` kabul edilmelidir.**

## ⌬ Fixture'lar

| Dosya | İçerik |
|---|---|
| `fixtures/stock.json` | RTX 3060, unlock öncesi gerçek ölçüm (5 yol) |
| `fixtures/unlocked.json` | Aynı makine, unlock sonrası gerçek ölçüm (5 yol) |
| `fixtures/corrupt_impossible.json` | **Kasıtlı bozuk**: 1396 TFLOPS. Negatif test için |
| `fixtures/phainou/stock.json` | RTX 3090, unlock öncesi gerçek ölçüm (300 tur) |
| `fixtures/phainou/unlocked-set2.json`, `unlocked-set3.json` | Aynı makine, unlock sonrası iki gerçek ölçüm (300 tur) |
| `fixtures/phainou/unlocked-twocard.json` | 3090, ikinci kart takılıyken, unlock sonrası (300 tur) |
| `fixtures/hoson-ikikart/unlocked.json` | 3060, ikinci kart olarak (x4), unlock sonrası (300 tur) |

Fixture'lar gerçek ölçümlerdir; hostname ve yerel DLL yolları temizlenmiştir.
Üretici betik: `tools/make-fixtures.js`.

Bu örnekte stok koşumu 300, unlock koşumu 30 iterasyon kullanır. Araç protokol
farkını bildirir. Eş protokollü yeniden hesaplamada FP16/FP32acc 1,63× ve
BF16/FP32acc 1,80× bulundu. TF32 için eş protokollü stok ölçümü eksik.
[Özgün ölçümler ve takip kaydı](https://github.com/physicsdolphin/nv-uefi-unlocker/issues/238).

| Yol | Stok | Unlock | Oran |
|---|---:|---:|---|
| fp16_fp32acc | 25.83 | 44.81 | ×1.735 |
| bf16_fp32acc | 25.57 | 49.37 | ×1.931 |
| tf32 | 12.26 | 25.08 | ×2.045 |
| fp16_fp16acc (kontrol) | 47.89 | 48.58 | ×1.014 |
| fp32 (kontrol) | 7.85 | 8.00 | ×1.019 |

## ᚠᚨᛁᚾᛟᚢ İkinci örnek: phainou · RTX 3090 (GA102) — 8 Aralık 2026

Zotac RTX 3090 Trinity · ASUS TUF B360-PRO GAMING (BIOS 3101) · i7-9700KF · PCIe 3.0 x16 ·
sürücü 610.88 · VBIOS 94.02.42.80.1f · güç sınırı 350 W · nv-uefi-unlocker v2.2.1.
Stok ve unlock aynı betik, aynı protokol: 4096³, **300 tur**, 5 ısınma. Bu kez protokol eşit.

    python -m seikilos validate --strict --max-tflops 285 fixtures/phainou/*.json
    python -m seikilos compare --stok fixtures/phainou/stock.json \
        --unlock fixtures/phainou/unlocked-set2.json --unlock fixtures/phainou/unlocked-set3.json

| Yol | Stok | Unlock (set 2 / set 3) | Oran |
|---|---:|---:|---|
| fp16_fp32acc | 69.42 | 118.79 / 116.20 | ×1.674–1.711 |
| bf16_fp32acc | 69.35 | 129.48 / 130.26 | ×1.866–1.879 |
| tf32 | 33.79 | 65.31 / 65.33 | ×1.932–1.933 |
| fp16_fp16acc (kontrol) | 133.13 | 131.96 / 131.95 | ×0.990 |
| fp32 (kontrol) | 23.59 | 25.08 / 25.07 | ×1.063 |

Hüküm: **ayırt edici: EVET**, iki kontrol yolu da ±%10 içinde düz.

Notlar (gizlenmeden):

- **`--max-tflops 285` gerekli.** 3090'ın FP16 biriktirmeli kontrol yolu stokta zaten ~133 TF;
  varsayılan 100 TF eşiği 3060 için seçildi ve bu kartta yanlış alarm verir.
- **İlk set (açılıştan 55 sn sonra) ayırt edici çıkmadı.** Kart soğuk başladı: kontrol yolu
  ~1740 MHz'de ×0,87–0,90 düştü. Set 2'de saat 1950–1980 MHz'e döndü ve kontrol yolu düzeldi.
  Ham set 1 depoda değil; ölçüm notu bu yüzden "açılıştan ~2 dk sonra ölç" der.
- Set 3 açılıştan ~11 dk sonra: aynı oranlar. Sürücü kilidi geri getirmedi.
- Bu anakart (ASUS TUF B360-PRO GAMING) için bilinen ilk kayıt: siyah ekran ya da donma olmadı.
- Hız güç tavanında sınırlı: en çok ~282 W ölçüldü, sınır 350 W.

### ᚠᚨᛁᚾᛟᚢ + ᚺᛟᛊᛟᚾ İki kart birlikte: phainou (RTX 3090) + hoson (RTX 3060) — 9 Aralık 2026

Aynı makineye ikinci kart olarak MSI RTX 3060 (GA106) takıldı: PCIe 3.0 x4, ayrı PSU.
`tx-select-bdf.txt` işareti olmadan v2.2.1 iki kartı tek açılışta sırayla işledi. Açılış kaydı:

| Kart | Varlık ailesi | Seçici sonucu | Sonuç |
|---|---|---|---|
| 10de:2204 RTX 3090 @01:00.0 | ga102 | SS0=0x88888888 SS1=0x8 | transaction complete |
| 10de:2504 RTX 3060 @03:00.0 | ga102 | SS0=0x88888888 SS1=0x8 | transaction complete |

"multi-GPU pass complete (2 target(s): 2 attempted, 0 skipped)". GA106 kartı da `ga102`
adlı aynı varlık dosyalarıyla işleniyor; "ga102 dosyaları yalnız 3090 içindir" varsayımı yanlıştır.

Aynı açılışta iki kart da ölçüldü (300 tur). Kart `CUDA_DEVICE_ORDER=PCI_BUS_ID` +
`CUDA_VISIBLE_DEVICES` ile seçildi. Ölçüm betiğinin telemetrisi (NVML, nvidia-smi) eskiden
hep 0 numaralı kartı okuyordu; `1.0.1-mgpu` kopyası ölçülen kartı okur, GEMM kodu aynıdır.
Her dosyada kart adı ve PCIe genişliği testle doğrulanır.

    python -m seikilos compare --stok fixtures/phainou/stock.json --unlock fixtures/phainou/unlocked-twocard.json
    python -m seikilos compare --stok fixtures/stock.json --unlock fixtures/hoson-ikikart/unlocked.json

| Yol | 3090 stok | 3090 unlock (iki kart) | Oran | 3060 stok* | 3060 unlock (iki kart, x4) | Oran |
|---|---:|---:|---|---:|---:|---|
| fp16_fp32acc | 69.42 | 123.18 | ×1.774 | 25.83 | 48.21 | ×1.866 |
| bf16_fp32acc | 69.35 | 129.51 | ×1.868 | 25.57 | 49.88 | ×1.951 |
| tf32 | 33.79 | 65.23 | ×1.930 | 12.26 | 25.71 | ×2.096 |
| fp16_fp16acc (kontrol) | 133.13 | 131.04 | ×0.984 | 47.89 | 47.54 | ×0.993 |
| fp32 (kontrol) | 23.59 | 24.88 | ×1.055 | 7.85 | 8.20 | ×1.044 |

Hüküm: iki kart için de **ayırt edici: EVET**, kontrol yolları düz.

- İkinci kart 3090'ın kazancını düşürmedi: tek kartlı ölçümle (×1,67–1,93) aynı aralık.
- 3060'ın x4 bağlantısı GEMM hızını etkilemedi: hesap kartın içinde döner, veri yolu kullanılmaz.
- \* **3060 stok değeri bu makinede değil.** Aynı kartın (aynı VBIOS) Ekim ölçümü: başka
  anakart, PCIe x16, sürücü 621.01. seikilos sürücü farkını uyarı olarak yazar. Bu makinede
  ayrı bir kilitsiz 3060 ölçümü planlanmıyor; kontrol yollarının düz kalması (×0,99 / ×1,04)
  oranın sürücü ya da saat farkından gelmediğini destekler.

## ✓ Testler

    python -m unittest discover -s tests -v

66 test: yükleme/şema, yeniden hesap, makulluk, karşılaştırma, kontrol grubu mantığı,
rapor üretimi ve kişisel veri temizliği.

## ⊘ Neyi yapmaz

- Donanıma yazmaz, GPU register'ı okumaz, sürücü yüklemez.
- Ölçüm **yapmaz**; yalnız var olan ölçüm dosyalarını denetler.
- Vendor firmware, imza, USB imajı veya özel anahtar **içermez**.
- Bir unlock'un kalıcı olduğunu kanıtlamaz; yalnız verilen koşumların matematiğini denetler.
- Oyun FPS'i veya LLM token/s hızını ölçmez (ayar ölçümleri `tuning/` altında, ayrı tutulur).

## ⚠ Yöntem sınırları

- **Oturum kimliği:** Araç koşum tarihlerini karşılaştırır. Aynı tarihte birden çok
  açılış gerçekleşebileceği için oturum kimliği ayrıca doğrulanmalıdır.
- **NVML örneklemesi:** Saat/güç ortalamaları az örnekle güvenilmez. Araç örnek sayısı eşiğin
  altındaysa uyarır.
- **Ortam eşleşmesi:** Sürücü, VBIOS veya GPU adı farklıysa uyarır; ama CPU, RAM, arka plan
  yükü gibi faktörleri göremez.
- **TF32 tek referans:** Bir stok baseline'da tf32 yolu yoksa oran hesaplanamaz; araç bunu
  "yalnız unlock'ta olan yollar" olarak listeler.

## § Lisans · License

MIT — bkz. LICENSE.

---

## ⌬ Usage and Methodology (English)

**seikilos does not measure anything.** It reads already-captured GPU GEMM benchmark
JSON files and audits their arithmetic, plausibility and comparison logic. It
never touches hardware, loads a driver, reads GPU registers, or runs a kernel.
Zero third-party dependencies (Python standard library only).

### Why it exists

A speed-up claim ("unlock gave 2x") is only defensible if three things hold:

1. **The arithmetic is right** — TFLOPS = FLOP / time. It can be misreported.
2. **The numbers are physically plausible** — an RTX 3060 cannot produce 1396 TFLOPS.
3. **The comparison is fair** — control paths must stay flat, and stock/unlock runs
   must share protocol, driver, VBIOS and boot.

seikilos checks all three and refuses to reduce a result to a single flattering ratio.

### Install and run

    git clone https://github.com/threnosgames/seikilos
    cd seikilos
    python -m seikilos validate  fixtures/stock.json
    python -m seikilos recompute fixtures/unlocked.json
    python -m seikilos compare   --stok fixtures/stock.json --unlock fixtures/unlocked.json

No installation step is required: every subcommand runs from the repository root
with the standard library alone. Python 3.9, 3.11 and 3.12 are tested in CI.

### Commands

| Command | Purpose |
|---|---|
| `validate <file...>` | Schema, arithmetic and plausibility checks. Exit 1 on any real problem. |
| `recompute <file>` | Recompute TFLOPS from `flop` and `sure_ms.medyan` and show the delta. |
| `compare --stok <f> --unlock <f>` | Ratio table, control-path verdict, discriminative verdict. |

### Key options

| Option | Effect |
|---|---|
| `--stok` (repeatable) | Supply two or more stock baselines. Ratios are computed as a full cross-product and reported as a min–max range. |
| `--unlock` (repeatable) | Supply one or more unlocked runs. |
| `--control-tolerance X` | Threshold for "control path stayed flat". A control ratio outside 1 ± X is reported as DEVIATED and destroys the discriminative verdict. The effective value is printed in the report. |
| `validate --strict` | Fail (exit 1) when `provenance` is not `measured`. |
| `--allow-non-measured` | `compare` refuses non-`measured` input by default; this overrides it and keeps the warning visible. |

### Provenance is enforced, not just recorded

Every measurement file carries `provenance`: `measured`, `fixture` or `simulated`.
`validate` warns on anything that is not `measured` and fails under `--strict`.
`compare` **refuses to run** on non-`measured` input unless `--allow-non-measured`
is passed, and the report always carries the warning. This makes it hard to pass
synthetic data off as a real measurement.

### Warnings that matter

seikilos emits an explicit warning when the two sides are not comparable:

- stock and unlocked runs come from **different boots/dates**
- **different driver**, **VBIOS** or GPU name
- **different `protocol.size` / `protocol.iters` / `protocol.warmup`**
  — a different iteration count changes thermal and power-throttle behaviour and
  can shift ratios on its own
- **fewer than 10 NVML samples** — clock and power averages are then indicative only

These are reported, never silently swallowed. A comparison with warnings is still
printed with its warnings. Capture dates alone cannot identify a boot session.

### Report output

`compare` writes UTF-8 Markdown to stdout and, with `--json-out PATH`, a
machine-readable JSON summary that includes every stock value, the median and the
ratio range, plus the effective control tolerance.

### Scope and limits

- Scope is **GEMM benchmark JSON only**. LLM token-rate data uses a different shape
  and is out of scope for the GEMM schema by design.
- It cannot verify that a measurement was honestly produced — only that it is
  internally consistent, physically plausible and fairly compared.
- It does not measure, does not benchmark, and does not modify any system.

### ᚠᚨᛁᚾᛟᚢ Second example: phainou · RTX 3090 (GA102)

`fixtures/phainou/` holds a real stock run and two real unlocked runs from a Zotac
RTX 3090 on an ASUS TUF B360-PRO GAMING (driver 610.88, nv-uefi-unlocker v2.2.1),
all at the same protocol (4096³, 300 iterations). Primary paths rose ×1.67–1.93
while both control paths stayed within ±10 % (discriminative: yes). Run `validate`
with `--max-tflops 285`: the card's FP16-accumulate control path is ~133 TF at stock,
above the 100 TF default chosen for the RTX 3060. A two-card boot (3090 + 3060) on
9 Dec 2026 completed the unlock transaction on both cards; GEMM runs in the same
boot gave ×1.77–1.93 on the 3090 and ×1.87–2.10 on the 3060 (PCIe 3.0 x4) with flat
control paths. The 3060 stock reference is the same card measured in October on
another board and driver; seikilos reports the driver difference.

### ᚢᚡ Tuning profiles (English)

`tuning/` holds the two undervolt profiles running on the Threnos Games workstation since 14 Dec 2026.
`phainou-uv-v2` (RTX 3090): stock V/F curve +105 MHz, capped at 1800 MHz from 875 mV, power limit 91 % (318.5 W).
`hoson-uv-v1` (RTX 3060): stock curve +100 MHz, 1800 MHz cap, power limit 88 % (149.6 W).
Fan fields are left empty so MSI Afterburner never touches the fans; FanControl owns them.
FurMark: phainou −2.5 % FPS for −30 W and −5 °C vs stock; hoson −5 % FPS for −20 W and −7 °C vs 170 W.
In-game (GTA, 5 min) phainou stays near 190 W, 1785–1800 MHz, under 55 °C.
Raw nvidia-smi logs are in `tuning/measurements/raw/`. Every card differs: validate stability on your own hardware.

---
**Threnos Games** · ᛊᛖᛁᚲᛁᛚᛟᛊ · github.com/threnosgames/seikilos
