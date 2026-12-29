"""Ölçümleri 128 baytlık şifreli çerçeveye koyar ve açar.

Hava çerçevesi:  robot no (1) | sayaç (4) | AES-256-GCM(şifreli 107 bayt) | doğrulama etiketi (16)
Robot no ve sayaç açıktır ama doğrulanır. Sayaç asla yinelenmez; GCM güvenliği buna bağlıdır.
"""
import math, os, sqlite3, struct
from dataclasses import dataclass
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

CERCEVE = 128
ACIK = 107
EN_COK = 11                                   # çerçeve başına ölçüm
SUPHE = {"mayin": 1, "kimyasal": 2, "biyolojik": 4}
ASIM, ARIZA = 8, 16
_ILK, _SONRA = struct.Struct(">BBIiiHB"), struct.Struct(">BhhHB")


@dataclass
class Olcum:
    zaman: int                                # unix saniyesi
    enlem: float
    boylam: float
    doz: float                                # uSv/h
    supheler: tuple = ()
    olcek_asimi: bool = False
    ariza: bool = False


def doz_kodla(d):
    """0,01 - 1 milyon uSv/h arasını yaklaşık %0,03 adımla 16 bite sığdırır."""
    return 0 if d < .01 else min(65535, 1 + round((math.log10(min(d, 1e6)) + 2) / 8 * 65534))


def doz_coz(k):
    return 0.0 if k == 0 else 10 ** ((k - 1) / 65534 * 8 - 2)


def _bayrak(o):
    return sum(SUPHE[s] for s in set(o.supheler)) | (ASIM if o.olcek_asimi else 0) | (ARIZA if o.ariza else 0)


def paketle(olcumler, pil=0):
    """(açık metin, sığan ölçüm sayısı). Sığmayan veya çok uzaktaki ölçüm sonraki çerçeveye kalır."""
    if not olcumler: raise ValueError("ölçüm yok")
    for o in olcumler:
        if not (abs(o.enlem) <= 90 and abs(o.boylam) <= 180 and math.isfinite(o.doz) and o.doz >= 0):
            raise ValueError("geçersiz ölçüm")
    ilk = olcumler[0]
    e, b, z = round(ilk.enlem * 1e6), round(ilk.boylam * 1e6), int(ilk.zaman)
    govde, n = b"", 1
    for o in olcumler[1:EN_COK]:
        e2, b2 = round(o.enlem * 1e6), round(o.boylam * 1e6)
        dz = round((o.zaman - z) / 2)
        if not (0 <= dz <= 255 and abs(e2 - e) < 32768 and abs(b2 - b) < 32768): break
        govde += _SONRA.pack(dz, e2 - e, b2 - b, doz_kodla(o.doz), _bayrak(o))
        e, b, z, n = e2, b2, z + 2 * dz, n + 1
    bas = _ILK.pack(n, max(0, min(100, int(pil))), int(ilk.zaman), round(ilk.enlem * 1e6),
                    round(ilk.boylam * 1e6), doz_kodla(ilk.doz), _bayrak(ilk))
    return (bas + govde).ljust(ACIK, b"\0"), n


def ac(m):
    n, pil, z, e, b, d, f = _ILK.unpack_from(m)
    if not 1 <= n <= EN_COK: raise ValueError("ölçüm sayısı")
    def yap(): return Olcum(z, e / 1e6, b / 1e6, doz_coz(d), tuple(s for s, k in SUPHE.items() if f & k), bool(f & ASIM), bool(f & ARIZA))
    o, y = [yap()], _ILK.size
    for _ in range(n - 1):
        dz, de, db, d, f = _SONRA.unpack_from(m, y)
        y += _SONRA.size; z += 2 * dz; e += de; b += db
        o.append(yap())
    return o, pil


def _nonce(robot, sayac): return b"KURT16" + struct.pack(">BxI", robot, sayac)


def sifrele(anahtar, robot, sayac, acik):
    if len(anahtar) != 32 or len(acik) != ACIK: raise ValueError("boyut")
    bas = struct.pack(">BI", robot, sayac)
    return bas + AESGCM(anahtar).encrypt(_nonce(robot, sayac), acik, bas)


def coz(anahtarlar, cerceve):
    """(robot, sayaç, açık metin) ya da None. Bozuk, sahte veya anahtarı bilinmeyen çerçeve None olur."""
    if len(cerceve) != CERCEVE: return None
    robot, sayac = struct.unpack(">BI", cerceve[:5])
    a = anahtarlar.get(robot)
    if a is None: return None
    try: return robot, sayac, AESGCM(a).decrypt(_nonce(robot, sayac), cerceve[5:], cerceve[:5])
    except InvalidTag: return None


class Sayac:
    """Elektrik kesilse de geri dönmeyen sayaç: numaralar kullanılmadan önce diske ayrılır."""
    def __init__(s, yol, blok=64):
        s.vt = sqlite3.connect(yol); s.blok = blok
        s.vt.execute("PRAGMA synchronous=FULL")
        s.vt.execute("CREATE TABLE IF NOT EXISTS sayac(tek INTEGER PRIMARY KEY CHECK(tek=1), sonraki INTEGER)")
        s.vt.execute("INSERT OR IGNORE INTO sayac VALUES(1,1)"); s.vt.commit()
        s.n = s.ust = s.vt.execute("SELECT sonraki FROM sayac").fetchone()[0]

    def al(s):
        if s.n >= s.ust:
            s.ust = s.n + s.blok
            if s.ust >= 2**32: raise RuntimeError("sayaç bitti: yeni anahtar üretin")
            with s.vt: s.vt.execute("UPDATE sayac SET sonraki=?", (s.ust,))
        s.n += 1
        return s.n - 1


def anahtar_oku(yol):
    if os.stat(yol).st_mode & 0o037: raise PermissionError(f"{yol}: izinler çok açık, 'chmod 640' yapın")
    a = bytes.fromhex(open(yol).read().strip())
    if len(a) != 32: raise ValueError(f"{yol}: 32 baytlık anahtar değil")
    return a
