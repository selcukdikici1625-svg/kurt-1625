"""Sürüş kararı: engelden dolanma, telsizle yönlendirme, ters dönünce doğrulma.

Bu dosya yalnız karar verir. Acil durdurma zinciri, tampon ve motor sürücü zaman aşımı donanımdadır;
bu program çökse bile robot durur. Doğrulma pistonları da acil durdurma zincirinden beslenir.
"""
import math
from . import engel
D = {n: i for i, n in enumerate(("BEKLE", "ELLE", "GOREV", "DOLANMA_ARIYOR", "YARDIM", "DEVRIK_SIREN", "DOGRULUYOR", "KOL_TOPLUYOR", "ACIL"))}
SIREN_S, DOGRULMA_S, KOL_HIZ, KOL_SON = 10., 90., 2.5, 83.     # s, s, derece/s, derece


class Surus:
    def __init__(s, otomatik_dogrul=True, en_hiz=.8):
        s.oto, s.en_hiz = otomatik_dogrul, en_hiz; s.d = "BEKLE"; s.h = None; s.hedefler = []; s.yol = None; s.komut = None; s.gorev = False
        s.t0 = s.tp = s.tk = -1e9; s.kol = {"sag": 0., "sol": 0.}; s.taraf = None; s.dogrul_izin = None; s.deneme = 0; s.t = None; s.not_ = ""; s.takildi = s.geri = None

    def _gec(s, d, t, n=""):
        if d != s.d: s.d, s.t0, s.not_ = d, t, n

    # --- dışarıdan gelenler
    def komut_al(s, k, t):
        """Doğrulanmış komut (komut.py). 'dur' her durumda ve hemen geçerlidir."""
        if k["tur"] == "dur":
            s.gorev = False; s.komut = None; s._kol_dur()
            if s.d not in ("ACIL",): s._gec("BEKLE", t, "telsizle durduruldu")
        elif k["tur"] == "sur": s.komut = k; s.gorev = False                   # elle sürüşten sonra görev ancak "devam" ile sürer
        elif k["tur"] == "devam": s.gorev = bool(s.hedefler); s.deneme = 0
        elif k["tur"] == "hedef": s.hedefler = list(k["hedefler"]); s.gorev = bool(s.hedefler); s.yol = None
        elif k["tur"] == "dogrult": s.dogrul_izin = True; s.deneme = 0
        elif k["tur"] == "dogrult_iptal": s._kol_dur()

    def _kol_dur(s):
        if s.d in ("DEVRIK_SIREN", "DOGRULUYOR", "KOL_TOPLUYOR") or max(s.kol.values()) > 0: s.dogrul_izin = False

    # --- her 50-100 ms'de bir
    def adim(s, t, x, y, yon, eg, acil_kapali, insan=False, konum_tamam=True):
        """eg: (ax, ay, az, devrik) KURT-IO'dan, mg; x robota önden bakınca sağ yan (3B modelde +x). acil_kapali: zincir sağlam mı.
        Döner: dict(v, w, sag, sol, siren): hız m/s, dönüş rad/s, kol açıları (derece), siren."""
        dt = 0 if s.t is None else max(0, min(.2, t - s.t)); s.t = t; s.h = s.h or engel.Harita(x, y)
        c = dict(v=0., w=0., siren=False, **s.kol)
        if not acil_kapali: s._gec("ACIL", t, "acil durdurma"); s.komut = None; s.gorev = False; s.dogrul_izin = None; return c
        if s.d == "ACIL": s._gec("BEKLE", t, "acil durdurma sıfırlandı")     # kendiliğinden yürümez: görev kapalı
        ax, ay, az, devrik = eg
        if devrik is None:                                                    # eğim sensörü arızalı
            if s.d != "BEKLE": s._gec("BEKLE", t, "eğim sensörü arızalı")
            return c
        if devrik or s.d in ("DEVRIK_SIREN", "DOGRULUYOR", "KOL_TOPLUYOR") or max(s.kol.values()) > 0: return s._dogrul(t, dt, ax, az, insan, devrik, c)
        yatis = math.degrees(math.acos(max(-1, min(1, az / max(1, math.sqrt(ax * ax + ay * ay + az * az))))))
        if yatis > 35 and s.d in ("GOREV", "ELLE", "DOLANMA_ARIYOR"): s._gec("YARDIM", t, "eğim çok dik"); s.gorev = False
        if insan: s._gec("BEKLE", t, "yakında insan var"); s.komut = None; return c
        d = s.h.uzaklik(t)
        if s.komut and t <= s.komut["bitis"]:                                 # elle sürüş: engel denetimi yine açık
            s._gec("ELLE", t); v, w = s.komut["hiz"] * s.en_hiz, s.komut["donus"] * .6
            if v > 0 and not engel.yol_acik(s.h, x, y, yon, v, w, t, d): v = 0.; s.not_ = "önünde engel var"
            return {**c, "v": v, "w": w}
        if s.komut: s.komut = None; s._gec("BEKLE", t, "telsiz komutu kesildi")
        if not s.gorev or s.d == "YARDIM" and t - s.t0 < 30:
            if s.d not in ("YARDIM",): s._gec("BEKLE", t, s.not_)
            return c
        if not konum_tamam: s._gec("BEKLE", t, "konum yok"); return c
        hx, hy = s.hedefler[0]
        if math.hypot(hx - x, hy - y) < 1.:
            s.hedefler.pop(0); s.yol = None; s.gorev = bool(s.hedefler); s.not_ = "hedefe varıldı"
            if not s.gorev: s._gec("BEKLE", t, "görev bitti")
            return c
        if s.geri and t < s.geri:                                             # sıkışınca arkasını gördüyse yarım metre geri
            if engel.yol_acik(s.h, x, y, yon, -.25, 0, t, d): return {**c, "v": -.25}
            s.geri = None
        if s.yol is None or t - s.tp > 1. and not s._yol_iyi(d, hx, hy) or t - s.tp > 8.:
            s.tp = t; s.yol = engel.planla(s.h, (x, y), (hx, hy), t)
            if s.yol is None:
                if s.d != "DOLANMA_ARIYOR" and s.d != "YARDIM": s._gec("DOLANMA_ARIYOR", t, "yol arıyor")
                if t - s.t0 > 20: s._gec("YARDIM", t, "çevresinden yol bulunamadı")
                return {**c, "w": .3 if d[tuple(s.h.yer(x, y))] > engel.YARICAP - .1 else 0.}     # etrafına bakınır
        s._gec("GOREV", t); v, w, s.yol = engel.izle(s.yol, x, y, yon, s.en_hiz)
        if not engel.yol_acik(s.h, x, y, yon, v, w, t, d):
            v = 0.; s.takildi = s.takildi or t
            if t - s.takildi > 3: s.geri = t + 2; s.takildi = None; s.yol = None
        else: s.takildi = None
        return {**c, "v": v, "w": w}

    def _yol_iyi(s, d, hx, hy):
        """Eldeki yol açıksa ona bağlı kalır; iki eşdeğer yol arasında gidip gelmeyi önler."""
        for p in s.yol:
            i, j = s.h.yer(*p)
            if 0 <= i < engel.N and 0 <= j < engel.N and d[i, j] < engel.YARICAP * .92: return False
        return len(s.yol) * engel.KARE > 5 or math.hypot(s.yol[-1][0] - hx, s.yol[-1][1] - hy) < 1.

    def _dogrul(s, t, dt, ax, az, insan, devrik, c):
        s.komut = None; s.yol = None
        if s.d not in ("DEVRIK_SIREN", "DOGRULUYOR", "KOL_TOPLUYOR", "YARDIM"):
            if devrik and s.dogrul_izin is not False and (s.oto or s.dogrul_izin): s.gorev = False; s._gec("DEVRIK_SIREN", t, "devrildi")
            elif devrik: s._gec("YARDIM", t, "devrildi, izin bekliyor")
            else: s._gec("KOL_TOPLUYOR", t)
        if s.d == "YARDIM":
            if devrik and s.dogrul_izin: s.dogrul_izin = None; s._gec("DEVRIK_SIREN", t, "telsizle izin verildi")
            elif not devrik and s.dogrul_izin is not False: s._gec("KOL_TOPLUYOR", t)
            return c
        if insan or s.dogrul_izin is False:                                   # kol olduğu yerde kalır
            s._gec("YARDIM", t, "yakında insan var" if insan else "doğrulma iptal edildi"); return c
        if s.d == "DEVRIK_SIREN":
            if not devrik: s._gec("KOL_TOPLUYOR", t)
            elif t - s.t0 >= SIREN_S:
                # "sag": 3B modeldeki +x yanı. O yana yatan robotta yerçekimi tepkisi sola iter: ax < 0. Yatılan taraftaki kol iter.
                s.taraf = "sag" if ax < 0 else "sol"; s.deneme += 1; s._gec("DOGRULUYOR", t, s.taraf + " kol itiyor")
            return {**c, "siren": True}
        if s.d == "DOGRULUYOR":
            c["siren"] = True
            if not devrik and az > 800: s._gec("KOL_TOPLUYOR", t, "doğruldu")
            elif t - s.t0 > DOGRULMA_S or s.kol[s.taraf] >= KOL_SON and t - s.t0 > KOL_SON / KOL_HIZ + 5: s._gec("YARDIM", t, "doğrulamadı"); s.dogrul_izin = None
            else: s.kol[s.taraf] = min(KOL_SON, s.kol[s.taraf] + KOL_HIZ * dt)
        elif s.d == "KOL_TOPLUYOR":
            c["siren"] = True
            for k in s.kol: s.kol[k] = max(0., s.kol[k] - KOL_HIZ * dt)
            if max(s.kol.values()) == 0: s.dogrul_izin = None; s._gec("BEKLE", t, "doğruldu, komut bekliyor")
        return {**c, **s.kol}
