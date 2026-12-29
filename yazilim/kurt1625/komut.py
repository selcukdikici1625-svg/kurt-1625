"""Şifreli yönlendirme komutları.

Yakın telsiz (868 MHz): 34 baytlık komut paketi, saniyede 10 kez. Robot sık sık rastgele bir "soru" yollar;
komut bu soruyu taşımıyorsa eskidir ve atılır. Böylece kaydedilip sonra çalınan komut işe yaramaz.
HF telsiz (uzak): yalnız DUR, DEVAM ve hedef listesi. Uzaktan elle sürüş yoktur; yayın 18 saniye sürer.
Komut anahtarları ölçüm anahtarından türetilir ama ondan ayrıdır.
"""
import math, os, struct
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from . import cerceve
TUR = {"sur": 1, "dur": 2, "devam": 3, "dogrult": 4, "dogrult_iptal": 5, "hedef": 6}
_AD = {v: k for k, v in TUR.items()}
_K = struct.Struct(">BbbH8s"); _D = struct.Struct(">BBbhhB8s")
KOMUT = 5 + _K.size + 16; DURUM = 5 + _D.size + 16
HF_OMUR = 900                                       # saniye


def anahtar_turet(ana, amac): return HKDF(hashes.SHA256(), 32, None, b"kurt1625/" + amac.encode()).derive(ana)
def _nonce(r, n): return b"KURT17" + struct.pack(">BxI", r, n)


class Uc:
    """Bağlantının bir ucu. rol: 'robot' veya 'istasyon'."""
    def __init__(s, ana, no, rol, sayac, son=0):
        g, a = ("durum", "komut") if rol == "robot" else ("komut", "durum")
        s.g, s.a = AESGCM(anahtar_turet(ana, g)), AESGCM(anahtar_turet(ana, a)); s.no, s.sayac, s.son = no, sayac, son
        s.sorular = []; s.soru = None

    def _kapat(s, m): b = struct.pack(">BI", s.no, n := s.sayac.al()); return b + s.g.encrypt(_nonce(s.no, n), m, b)

    def _ac(s, p, boy):
        if len(p) != boy: return None
        r, n = struct.unpack(">BI", p[:5])
        if r != s.no or n <= s.son: return None
        try: m = s.a.decrypt(_nonce(r, n), p[5:], p[:5])
        except InvalidTag: return None
        s.son = n; return m

    # istasyon
    def komut(s, tur, hiz=0, donus=0, sure_ms=400):
        """hiz ve donus: -100..100 (yüzde). Robotun son sorusu bilinmeden komut üretilmez."""
        if s.soru is None: raise RuntimeError("robottan henüz durum gelmedi")
        return s._kapat(_K.pack(TUR[tur], round(max(-100, min(100, hiz))), round(max(-100, min(100, donus))), sure_ms, s.soru))

    def durum_ac(s, p):
        m = s._ac(p, DURUM)
        if m is None: return None
        d, pil, hiz, sag, on, bayrak, s.soru = _D.unpack(m)
        return dict(durum=d, pil=pil, hiz=hiz / 50, yatis=sag / 10, egim=on / 10, engel=bool(bayrak & 1), acil=bool(bayrak & 2), insan=bool(bayrak & 4))

    # robot
    def durum(s, t, d, pil, hiz, yatis, egim, engel=False, acil=False, insan=False):
        q = os.urandom(8); s.sorular = [x for x in s.sorular if t - x[0] < 1.5] + [(t, q)]
        return s._kapat(_D.pack(d, pil, round(hiz * 50), round(yatis * 10), round(egim * 10), engel | acil << 1 | insan << 2, q))

    def komut_ac(s, p, t):
        m = s._ac(p, KOMUT)
        if m is None: return None
        k, hiz, donus, ms, q = _K.unpack(m)
        if k not in _AD or not any(q == x and t - z < 1.5 for z, x in s.sorular): return None
        return dict(tur=_AD[k], hiz=hiz / 100, donus=donus / 100, bitis=t + min(ms, 500) / 1000)


# ---- HF: 128 baytlık çerçeve, 107 bayt içerik
def hf_paketle(ana, no, sayac, tur, t, hedefler=()):
    if tur not in ("dur", "devam", "hedef") or len(hedefler) > 12: raise ValueError("HF ile yollanamaz")
    m = struct.pack(">BIB", TUR[tur], int(t), len(hedefler))
    for e, b in hedefler:
        if not (abs(e) <= 90 and abs(b) <= 180): raise ValueError("hedef")
        m += struct.pack(">ii", round(e * 1e6), round(b * 1e6))
    return cerceve.sifrele(anahtar_turet(ana, "hf-komut"), no, sayac.al(), m.ljust(cerceve.ACIK, b"\0"))


def hf_ac(ana, no, p, t, son):
    """(komut, yeni son sayaç) ya da (None, son). Eski, yinelenen veya bozuk çerçeve reddedilir."""
    r = cerceve.coz({no: anahtar_turet(ana, "hf-komut")}, p)
    if not r or r[1] <= son: return None, son
    k, z, n = struct.unpack_from(">BIB", r[2])
    if k not in _AD or n > 12 or abs(t - z) > HF_OMUR: return None, r[1]
    h = [tuple(x / 1e6 for x in struct.unpack_from(">ii", r[2], 6 + 8 * i)) for i in range(n)]
    return dict(tur=_AD[k], hedefler=h), r[1]


class Hat:
    """Seri telsiz modemde paket ayırma: 0xC5 0x16 uzunluk paket. Doğruluğu şifre etiketi sağlar."""
    def __init__(s): s.t = b""
    @staticmethod
    def sar(p): return b"\xc5\x16" + bytes([len(p)]) + p
    def ekle(s, b):
        s.t += b; c = []
        while (i := s.t.find(b"\xc5\x16")) >= 0:
            s.t = s.t[i:]
            if len(s.t) < 3: break
            if s.t[2] not in (KOMUT, DURUM): s.t = s.t[2:]; continue
            if len(s.t) < 3 + s.t[2]: break
            c.append(s.t[3:3 + s.t[2]]); s.t = s.t[3 + s.t[2]:]
        else: s.t = s.t[-1:]
        return c
