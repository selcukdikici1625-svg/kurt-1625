"""Sahte görev -> şifreleme -> HF modem -> bozuk kanal -> alıcı -> harita. Saha 0,0 noktasında, hayalîdir."""
import http.client, json, math, os, random, secrets, sys, tempfile, threading, time
from http.server import ThreadingHTTPServer
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kurt1625 import alici, ayar, cerceve, frekans, gama, kanal, konum, modem, robot
D = tempfile.mkdtemp(); K = {1: secrets.token_bytes(32)}
# çerçeve
o = [cerceve.Olcum(1767000000 + 20 * i, .001 + i * 1e-4, -.002, .1 * 3 ** i, ("mayin",) if i == 4 else (), i == 9, i == 10) for i in range(14)]
m, n = cerceve.paketle(o, 87); g, pil = cerceve.ac(m); assert (n, pil, len(m)) == (11, 87, 107)
for a, b in zip(o, g): assert abs(a.enlem - b.enlem) < 1e-6 and abs(a.doz / b.doz - 1) < 3e-4 and (a.zaman, a.supheler, a.olcek_asimi, a.ariza) == (b.zaman, b.supheler, b.olcek_asimi, b.ariza)
c = cerceve.sifrele(K[1], 1, 5, m); assert len(c) == 128 and cerceve.coz(K, c) == (1, 5, m)
for i in range(128): b = bytearray(c); b[i] ^= 1; assert cerceve.coz(K, bytes(b)) is None
assert cerceve.coz({1: secrets.token_bytes(32)}, c) is None and cerceve.coz({}, c) is None
assert cerceve.paketle([o[0], cerceve.Olcum(o[0].zaman, 5, 5, 1)])[1] == 1
# sayaç yeniden başlatmada geri dönmez
s = cerceve.Sayac(D + "/s.db"); a = [s.al() for _ in range(70)]; assert a == list(range(1, 71)); assert cerceve.Sayac(D + "/s.db").al() > 70
# ayar kilidi
for t in ({}, dict(izin_belgesi="x", frekanslar_khz=[], guc_w=1, en_cok_guc_w=1), dict(izin_belgesi="x", frekanslar_khz=[5000], guc_w=50, en_cok_guc_w=20)):
    try: ayar.frekans_denetle(t); raise AssertionError("verici izinsiz açıldı")
    except SystemExit: pass
assert frekans.sirala([3500, 7000], 39, 35, 1782034800)[0] == 7000 and frekans.sirala([3500, 7000], 39, 35, 1782075600)[0] == 3500
assert konum.cevir({"class": "TPV", "mode": 3, "lat": 1, "lon": 2, "epx": 5, "epy": 5})["hdop"] == 1 and gama.coz("30,0.17,OK\n")["doz"] == .17
# görev
T = robot.Toplayici(robot.Sira(D + "/r.db")); random.seed(1625); t = time.time() - 7200; T.al(dict(tur="pil", yuzde=81), t); de = 1 / 111320; adet = 0
for sat in range(22):
    for k in (range(33) if sat % 2 == 0 else range(32, -1, -1)):
        e, b = (sat * 20 + 5) * de, (k * 20 + 5) * de; t += 8
        T.al(dict(tur="gama", doz=round(.09 + random.random() * .05 + 160 * math.exp(-((sat - 14) ** 2 / 22 + (k - 24) ** 2 / 30)), 3)), t)
        if (sat, k) in ((4, 8), (17, 5)): T.al(dict(tur="suphe", sinif="mayin" if sat == 4 else "kimyasal"), t)
        adet += T.al(dict(tur="konum", enlem=e, boylam=b, hdop=.9), t) is not None
assert T.al(dict(tur="konum", enlem=.01, boylam=.01, hdop=9), t) is None
eski = T.al(dict(tur="konum", enlem=e + 100 * de, boylam=b, hdop=.9), t + 60); assert eski.ariza
S = cerceve.Sayac(D + "/r_s.db"); C = []
while (h := robot.cerceve_hazirla(T.sira, S, K[1], 1, T.pil)): T.sira.gitti(h[0]); C.append(h[1])
assert T.sira.bekleyen()[0] == 0; print(adet + 1, "ölçüm,", len(C), "şifreli çerçeve")
# ilk 6 çerçeve gerçekten sesten geçer, kalanı yedek kanaldan
depo = alici.Depo(D + "/a.db"); srv = ThreadingHTTPServer(("127.0.0.1", 0), alici.web(depo, K, True)); threading.Thread(target=srv.serve_forever, daemon=True).start()
x = np.concatenate([np.r_[np.zeros(9000), modem.tonla(c)] for c in C[:6]] + [np.zeros(9000)]); y = kanal.gecir(x, 3, "orta", 35, 3)
pcm = (y / np.abs(y).max() * 30000).astype("<i2").tobytes(); yer = [0]
def akis(n): r = pcm[yer[0]:yer[0] + 2 * n]; yer[0] += 2 * n; return r
alici.dinle(depo, K, akis, "hf-deneme"); v = depo.ac(); hf = v.execute("SELECT count(*) FROM cerceve").fetchone()[0]; print("HF kanalından çözülen:", hf, "/ 6"); assert hf >= 5
def post(b): q = http.client.HTTPConnection("127.0.0.1", srv.server_port); q.request("POST", "/api/cerceve", b); return q.getresponse().status
assert {post(c) for c in C[:6]} <= {200, 201} and all(post(c) == 201 for c in C[6:]) and post(C[0]) == 200 and post(secrets.token_bytes(128)) == 401 and post(b"x") == 413
def get(u): q = http.client.HTTPConnection("127.0.0.1", srv.server_port); q.request("GET", u); return q.getresponse().read().decode("utf-8-sig")
A = json.loads(get("/api/araziler.geojson"))["features"]; from collections import Counter; k = Counter(f["properties"]["sinif"] for f in A); print(dict(k))
assert v.execute("SELECT count(*) FROM olcum").fetchone()[0] == adet + 1 and k["Şüpheli"] == 18 and k["Acil tahliye düzeyi"]
assert len(json.loads(get("/api/supheler.geojson"))["features"]) == 2 and json.loads(get("/api/durum"))["robotlar"][0]["pil"] == 81 and "Şüpheli" in get("/api/araziler.csv")
print("uçtan uca test tamam")
if "--bekle" in sys.argv: print(srv.server_port, flush=True); time.sleep(600)
