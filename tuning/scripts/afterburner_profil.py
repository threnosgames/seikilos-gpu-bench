"""seikilos / Threnos Games - MSI Afterburner Profile4 ureteci (phainou-uv-v2 + hoson-uv-v1).
Fan alanlari BOS -> Afterburner fana dokunmaz (fanlari FanControl yonetir).
phainou (RTX 3090): kartin STOK egrisi ([Defaults]) +105 MHz, 1800 MHz tavan (~875 mV), guc %91.
hoson (RTX 3060): Profile1 egrisi +100 MHz, 1800 MHz tavan (~950 mV), guc %88.
Kullanim: python afterburner_profil.py <Afterburner Profiles klasoru kopyasi> <cikti klasoru>"""
import re, struct, sys, os

SRC, DST = sys.argv[1], sys.argv[2]
PHAINOU = 'VEN_10DE&DEV_2204&SUBSYS_161319DA&REV_A1&BUS_1&DEV_0&FN_0.cfg'
HOSON = 'VEN_10DE&DEV_2504&SUBSYS_397D1462&REV_A1&BUS_3&DEV_0&FN_0.cfg'

def section(txt, name):
    m = re.search(r'\[' + name + r'\]\n(.*?)(?=\n\[|\Z)', txt, re.S)
    return dict(l.split('=', 1) for l in m.group(1).splitlines() if '=' in l)

def decode(hx):
    b = bytes.fromhex(hx); n = struct.unpack('<I', b[4:8])[0]
    return b, n, [list(struct.unpack('<fff', b[12 + i*12:24 + i*12])) for i in range(n)]

def encode(b, n, pts):
    out = bytearray(b)
    for i, p in enumerate(pts):
        out[12 + i*12:24 + i*12] = struct.pack('<fff', *p)
    return out.hex().upper()

def build(pl, boost, vf):
    return ('[Profile4]\nFormat=2\nPowerLimit=%d\nThermalLimit=\nThermalPrioritize=0\nCoreClkBoost=%d\n'
            'VFCurve=%s\nMemClkBoost=0\nFanMode=\nFanSpeed=\nFanMode2=\nFanSpeed2=\n') % (pl, boost, vf)

def write(fn, prof):
    txt = open(os.path.join(SRC, fn), encoding='latin-1').read().replace('\r\n', '\n')
    txt = re.sub(r'\[Profile4\]\n.*?(?=\n\[|\Z)\n?', '', txt, flags=re.S)       # eski Profile4 cikar
    txt = txt.replace('[Defaults]', prof + '[Defaults]', 1)
    open(os.path.join(DST, fn), 'w', encoding='latin-1', newline='\r\n').write(txt)

# phainou (v2): eski v1 egrisi 850 mV altinda -250 MHz idi -> guc sinirli yukte stoktan dusuk saat.
# FurMark 350 W: v1 186 FPS, stok 202. v2: STOK egri +105 MHz, 1800 tavan (~875 mV).
t = open(os.path.join(SRC, PHAINOU), encoding='latin-1').read().replace('\r\n', '\n')
b, n, pts = decode(section(t, 'Defaults')['VFCurve'])
for p in pts:
    p[2] = min(p[1] + 105.0, 1800.0) - p[1]
write(PHAINOU, build(91, 0, encode(b, n, pts)))

# hoson
t = open(os.path.join(SRC, HOSON), encoding='latin-1').read().replace('\r\n', '\n')
p1 = section(t, 'Profile1')
b, n, pts = decode(p1['VFCurve'])
for p in pts:                         # p = [mV, taban MHz, ofset]
    hedef = min(p[1] + 100.0, 1800.0)
    p[2] = hedef - p[1]
write(HOSON, build(88, 0, encode(b, n, pts)))   # ~150 W (FurMark: 111 FPS, 57 C)
print('tamam')
