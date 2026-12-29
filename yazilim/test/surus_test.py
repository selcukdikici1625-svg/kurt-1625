"""Sürüş denemesi: rastgele hayalî arazilerde dolanma, telsiz komutları, devrilme ve doğrulma."""
import math, os, secrets, sys, tempfile, time, json
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kurt1625 import cerceve, engel, komut, surus


class Dunya:
    """5 cm'lik yükseklik haritası, basit lidar ve paletli robot."""
    R = .05
    def __init__(s, tohum, n=22, boy=44, en=30):
        r = np.random.default_rng(tohum); s.boy, s.en = boy, en; s.z = np.zeros((int(boy / s.R), int(en / s.R))); s.engel = np.zeros_like(s.z, bool); s.tur = []
        X = (np.arange(s.z.shape[0]) + .5) * s.R; Y = (np.arange(s.z.shape[1]) + .5) * s.R
        s.z += .04 * np.sin(X / 3)[:, None] * np.cos(Y / 4)[None]
        for k in range(n):
            x, y = r.uniform(5, boy - 5), r.uniform(1, en - 1); t = r.choice(["kaya", "alcak", "duvar", "cukur"], p=[.45, .25, .18, .12]); a = r.uniform(0, math.pi)
            if t == "kaya": q, h = (r.uniform(.3, 1.2),) * 2, r.uniform(.4, 1.5)
            elif t == "alcak": q, h = (r.uniform(.3, 1.),) * 2, r.uniform(.04, .09)
            elif t == "duvar": q, h = (r.uniform(1.5, 4), .2), 1.2
            else: q, h = (r.uniform(.5, 1.2), r.uniform(.5, 1.)), -r.uniform(.5, 1.)
            u = (X[:, None] - x) * math.cos(a) + (Y[None] - y) * math.sin(a); v = -(X[:, None] - x) * math.sin(a) + (Y[None] - y) * math.cos(a)
            m = (abs(u) < q[0]) & (abs(v) < q[1]) if t in ("duvar", "cukur") else u * u + v * v < q[0] ** 2
            s.z = np.where(m, h, s.z); s.engel = np.where(m, t != "alcak", s.engel); s.tur.append((t, x, y, q, a, h))
    def yuk(s, x, y):
        i, j = np.floor(np.asarray(x) / s.R).astype(int), np.floor(np.asarray(y) / s.R).astype(int); ic = (i >= 0) & (j >= 0) & (i < s.z.shape[0]) & (j < s.z.shape[1])
        return np.where(ic, s.z[np.clip(i, 0, s.z.shape[0] - 1), np.clip(j, 0, s.z.shape[1] - 1)], 2.)      # saha kenarı duvar
    def lidar(s, x, y, yon, g, menzil=12., h=1.35):
        """16 katlı tarayıcı gibi: her yönde ışının ilk değdiği nokta, 2 cm gürültü. h: direkteki lidar yüksekliği."""
        a = yon + np.radians(np.arange(0, 360, 1.5))[:, None, None]; e = np.radians(np.linspace(-48, 6, 32))[None, :, None]; u = np.arange(.4, menzil, .06)[None, None]
        X, Y, Z = x + u * np.cos(a) * np.cos(e), y + u * np.sin(a) * np.cos(e), h + s.yuk(x, y) * 0 + u * np.sin(e)
        v = Z <= s.yuk(X, Y); k = v.argmax(2); var = v.any(2); I, J = np.nonzero(var); K = k[I, J]
        px, py = np.broadcast_to(X, v.shape)[I, J, K], np.broadcast_to(Y, v.shape)[I, J, K]; pz = np.minimum(np.broadcast_to(Z, v.shape)[I, J, K], s.yuk(px, py)) if False else np.broadcast_to(Z, v.shape)[I, J, K]
        return np.c_[px, py, pz] + g.normal(0, .015, (len(I), 3))
    def carpti(s, x, y, yon):
        u, v = np.meshgrid(np.linspace(-.8, .8, 17), np.linspace(-.62, .62, 13)); X, Y = x + u * math.cos(yon) - v * math.sin(yon), y + u * math.sin(yon) + v * math.cos(yon)
        i, j = (X / s.R).astype(int), (Y / s.R).astype(int); ic = (i >= 0) & (j >= 0) & (i < s.z.shape[0]) & (j < s.z.shape[1])
        return bool((~ic).any() or s.engel[i[ic], j[ic]].any())


def kos(tohum, sure=240, n=22, kayit=None):
    W = Dunya(tohum, n); g = np.random.default_rng(tohum + 999); bas, son = (2.5, 15.), (41.5, 15.)
    for c in (bas, son):                                        # başlangıç ve hedef çevresi boş
        X = (np.arange(W.z.shape[0]) + .5) * W.R; Y = (np.arange(W.z.shape[1]) + .5) * W.R; m = (X[:, None] - c[0]) ** 2 + (Y[None] - c[1]) ** 2 < 2.4 ** 2; W.z[m] = 0; W.engel[m] = 0
    S = surus.Surus(); S.h = engel.Harita(*bas); S.komut_al(dict(tur="hedef", hedefler=[son]), 0); x, y, yon = *bas, 0.; v = w = 0.; uz = 0; engelli = 0
    for k in range(int(sure * 10)):
        t = k / 10
        if k % 2 == 0: S.h.ekle(W.lidar(x, y, yon, g), x, y, t)
        c = S.adim(t, x + g.normal(0, .02), y + g.normal(0, .02), yon + g.normal(0, .005), (0, 0, 1000, False), True)
        v += max(-.12, min(.12, c["v"] - v)); w += max(-.15, min(.15, c["w"] - w)); yon += w * .1; x += v * .1 * math.cos(yon); y += v * .1 * math.sin(yon); uz += abs(v) * .1
        if kayit is not None: kayit.append((t, x, y, yon, S.d, None if S.yol is None or k % 5 else S.yol[::3]))
        if W.carpti(x, y, yon): return "ÇARPTI", t, uz, W
        if S.d == "BEKLE" and k > 5: return "VARDI", t, uz, W
        if S.d == "YARDIM": return "YOL YOK, DURDU", t, uz, W
    return "SÜRE", t, uz, W


def telsiz():
    a = secrets.token_bytes(32); d = tempfile.mkdtemp(); R = komut.Uc(a, 1, "robot", cerceve.Sayac(d + "/r")); I = komut.Uc(a, 1, "istasyon", cerceve.Sayac(d + "/i"))
    try: I.komut("sur"); raise AssertionError
    except RuntimeError: pass
    q = I.durum_ac(R.durum(0., 2, 77, .5, -3.2, 4, engel=True)); assert q["pil"] == 77 and q["yatis"] == -3.2 and q["engel"] and not q["acil"]
    p = I.komut("sur", 60, -20); k = R.komut_ac(p, .3); assert k["tur"] == "sur" and k["hiz"] == .6 and abs(k["bitis"] - .7) < 1e-9
    assert R.komut_ac(p, .35) is None                                    # aynı komut ikinci kez
    p = I.komut("sur", 100); assert R.komut_ac(p, 5.) is None            # geciktirilmiş komut
    R.durum(5., 2, 77, 0, 0, 0); assert R.komut_ac(I.komut("sur", 100), 5.1) is None      # yeni soruyu bilmeyen istasyon
    p = bytearray(I.komut("dur")); red = 0
    for i in range(len(p)): b = bytearray(p); b[i] ^= 4; red += R.komut_ac(bytes(b), 5.1) is None
    assert red == len(p); J = komut.Uc(secrets.token_bytes(32), 1, "istasyon", cerceve.Sayac(d + "/j")); J.soru = R.sorular[-1][1]; J.sayac.n = 50; J.sayac.ust = 99; assert R.komut_ac(J.komut("dur"), 5.1) is None
    H = komut.Hat(); I.durum_ac(R.durum(6., 2, 7, 0, 0, 0)); p = I.komut("dur"); akis = b"\x01\xc5" + H.sar(p)[:9]; assert H.ekle(akis) == [] and H.ekle(H.sar(p)[9:] + b"\xc5") == [p] and R.komut_ac(p, 6.2)["tur"] == "dur"
    s = cerceve.Sayac(d + "/h"); h = [(39.1, 35.2), (39.2, 35.3)]; p = komut.hf_paketle(a, 1, s, "hedef", 1000, h); k, son = komut.hf_ac(a, 1, p, 1100, 0); assert k["hedefler"] == h and komut.hf_ac(a, 1, p, 1100, son)[0] is None
    assert komut.hf_ac(a, 1, komut.hf_paketle(a, 1, s, "devam", 1000), 5000, son)[0] is None
    try: komut.hf_paketle(a, 1, s, "sur", 0); raise AssertionError
    except ValueError: pass
    # bağlantı kopunca durur; engele elle de sürülemez; dur her şeyi keser
    S = surus.Surus(); S.h = engel.Harita(); x, y = np.meshgrid(np.arange(-6, 6, .1), np.arange(-6, 6, .1)); z = np.where((x > 2.6) & (abs(y) < 2), 1., 0.); D = (0, 0, 1000, False)
    S.h.ekle(np.c_[x.ravel(), y.ravel(), z.ravel()], 0, 0, 0); S.komut_al(dict(tur="sur", hiz=1, donus=0, bitis=.4), 0)
    assert S.adim(.1, -2, 0, 0, D, True)["v"] > .7 and S.adim(.5, -2, 0, 0, D, True)["v"] == 0 and S.d == "BEKLE"
    S.komut_al(dict(tur="sur", hiz=1, donus=0, bitis=1.4), 1); assert S.adim(1.1, 1.3, 0, 0, D, True)["v"] == 0 and S.d == "ELLE"
    S.komut_al(dict(tur="hedef", hedefler=[(-5, 0)]), 2); S.adim(2, 0, 0, 0, D, True); S.komut_al(dict(tur="dur"), 2.1); c = S.adim(2.2, 0, 0, 0, D, True); assert c["v"] == c["w"] == 0 and S.d == "BEKLE"
    S.komut_al(dict(tur="hedef", hedefler=[(-5, 0)]), 3); assert S.adim(3, 0, 0, 0, D, False)["v"] == 0 and S.d == "ACIL"; assert S.adim(3.1, 0, 0, 0, D, True)["v"] == 0 and not S.gorev
    S.komut_al(dict(tur="hedef", hedefler=[(-5, 0)]), 4); assert S.adim(4, 0, 0, 0, D, True, insan=True)["v"] == 0
    # mayın kuşkusu: 6 m'den yakına girmez
    S = surus.Surus(); S.h = engel.Harita(); X, Y = np.meshgrid(np.arange(-14, 14, .1), np.arange(-14, 14, .1)); S.h.ekle(np.c_[X.ravel(), Y.ravel(), 0 * X.ravel()], 0, 0, 0); S.h.yasak = [(0, 0)]
    y = engel.planla(S.h, (-10, 0), (10, 0), 0); e = min(math.hypot(*p) for p in y); assert e > 5.7, e
    print("telsiz, durdurma ve yasak bölge denetimleri: tamam; mayın kuşkusuna en yakın geçiş %.1f m" % e)


def devrilme():
    for ad, ax, taraf in (("sağ yanına", -1000, "sag"), ("sol yanına", 1000, "sol")):
        S = surus.Surus(); t = 0.; siren = 0.; en = 0; itti = None
        while t < 200:
            k = S.kol[taraf]; kalk = k >= 54; e = (0, 0, 1000, False) if kalk or itti and itti < t - 0 and S.d == "KOL_TOPLUYOR" else (ax, 0, 50, True)
            c = S.adim(t, 0, 0, 0, e, True); assert c["v"] == c["w"] == 0; en = max(en, c[taraf]); assert c["sag" if taraf == "sol" else "sol"] == 0
            if c[taraf] and itti is None: itti = t; assert t >= surus.SIREN_S
            t += .1
            if S.d == "BEKLE" and itti: break
        assert S.d == "BEKLE" and en < 60 and max(S.kol.values()) == 0; print(f"{ad} devrildi: {itti:.0f} s siren, {t:.0f} s'de doğruldu, kol en çok {en:.0f}°")
    S = surus.Surus(); T = (-1000, 0, 0, True)
    for k in range(150): S.adim(k / 10, 0, 0, 0, T, True)
    a = S.kol["sag"]; assert a > 0; S.adim(15, 0, 0, 0, T, True, insan=True); [S.adim(15 + k / 10, 0, 0, 0, T, True) for k in range(50)]; assert S.d == "YARDIM" and S.kol["sag"] == a          # insan görünce durur, kendi başlamaz
    S.komut_al(dict(tur="dogrult"), 21); [S.adim(21 + k / 10, 0, 0, 0, T, True) for k in range(120)]; assert S.kol["sag"] > a; S.komut_al(dict(tur="dogrult_iptal"), 34); b = S.kol["sag"]; S.adim(34, 0, 0, 0, T, True); assert S.d == "YARDIM" and S.kol["sag"] == b
    S = surus.Surus(); S.adim(0, 0, 0, 0, T, True); [S.adim(k / 10, 0, 0, 0, T, True) for k in range(1, 200)]; b = S.kol["sag"]; S.adim(20, 0, 0, 0, T, False); assert S.d == "ACIL" and S.kol["sag"] == b
    S = surus.Surus(); [S.adim(k / 10, 0, 0, 0, T, True) for k in range(1600)]; assert S.d == "YARDIM" and S.not_ == "doğrulamadı"
    print("doğrulma: insan, iptal, acil durdurma ve süre aşımı denetimleri tamam")


if __name__ == "__main__":
    telsiz(); devrilme(); n = int(sys.argv[1]) if len(sys.argv) > 1 else 12; R = {}; t0 = time.time(); yol = []
    for k in range(n):
        s, t, u, _ = kos(k); R.setdefault(s, []).append(k)
        if s == "VARDI": yol.append(u)
    print({k: len(v) for k, v in R.items()}, "ortalama yol %.1f m (düz hat 39 m), %.0f s" % (np.mean(yol), time.time() - t0)); print({k: v for k, v in R.items() if k != "VARDI"})
    json.dump({k: v for k, v in R.items()}, open("/tmp/surus.json", "w")); assert "ÇARPTI" not in R
