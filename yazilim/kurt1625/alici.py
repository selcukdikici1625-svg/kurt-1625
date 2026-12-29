"""Alıcı istasyonu: HF sesini dinler, çerçeveyi bulur, şifresini çözer, haritaya işler ve yayımlar."""
import argparse, csv, hashlib, io, json, logging, math, sqlite3, subprocess, threading, time, wave
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import numpy as np
from . import SURUM, ayar, cerceve, modem
G = logging.getLogger("kurt-alici")
KARE_M, EN_AZ, FON, ADAY, YARI = 50, 5, .10, .3, 30.17
AD = {"mayin": "Mayın / patlayıcı", "kimyasal": "Kimyasal kalıntı", "biyolojik": "Biyolojik kalıntı"}
UYARI = "İşaretsiz veya düşük dozlu alan güvenli demek değildir. Yerleşim kararı yetkili kurum etüdüyle verilir."
STATIK = Path(__file__).parent / "statik"


class Depo:
    def __init__(s, yol):
        s.yol = yol; v = s.ac(); v.execute("PRAGMA journal_mode=WAL")
        v.executescript("""
        CREATE TABLE IF NOT EXISTS cerceve(robot INT, sayac INT, alindi INT, kanal TEXT, snr REAL, kayma REAL, pil INT, PRIMARY KEY(robot,sayac));
        CREATE TABLE IF NOT EXISTS olcum(id INTEGER PRIMARY KEY, robot INT, sayac INT, zaman INT, enlem REAL, boylam REAL, doz REAL, asim INT, ariza INT);
        CREATE TABLE IF NOT EXISTS suphe(id INTEGER PRIMARY KEY, robot INT, zaman INT, enlem REAL, boylam REAL, tur TEXT, durum TEXT DEFAULT 'açık', uzman TEXT, belge TEXT, kapanis TEXT);
        CREATE TABLE IF NOT EXISTS red(zaman INT, kanal TEXT, ozet TEXT);"""); v.close()

    def ac(s): v = sqlite3.connect(s.yol, timeout=10); v.row_factory = sqlite3.Row; return v

    def isle(s, anahtarlar, c, kanal, snr=None, kayma=None):
        """'yeni', 'yinelenen' veya 'red'."""
        v = s.ac()
        try:
            r = cerceve.coz(anahtarlar, c)
            if r:
                try: o, pil = cerceve.ac(r[2])
                except ValueError: r = None
            if not r:
                with v: v.execute("INSERT INTO red VALUES(?,?,?)", (int(time.time()), kanal, hashlib.sha256(c).hexdigest()[:16]))
                return "red"
            try:
                with v:
                    v.execute("INSERT INTO cerceve VALUES(?,?,?,?,?,?,?)", (r[0], r[1], int(time.time()), kanal, snr, kayma, pil))
                    for x in o:
                        v.execute("INSERT INTO olcum(robot,sayac,zaman,enlem,boylam,doz,asim,ariza) VALUES(?,?,?,?,?,?,?,?)", (r[0], r[1], x.zaman, x.enlem, x.boylam, x.doz, x.olcek_asimi, x.ariza))
                        for t in x.supheler: v.execute("INSERT INTO suphe(robot,zaman,enlem,boylam,tur) VALUES(?,?,?,?,?)", (r[0], x.zaman, x.enlem, x.boylam, t))
            except sqlite3.IntegrityError: return "yinelenen"
            return "yeni"
        finally: v.close()


def kare(e, b):
    de = KARE_M / 111320; i = math.floor(e / de); db = KARE_M / (111320 * max(.01, math.cos(math.radians((i + .5) * de))))
    return i, math.floor(b / db), de, db


def bekleme(d): return 0 if d < ADAY else math.ceil(YARI * math.log2((d - FON) / (ADAY - FON)))


def araziler(v):
    K, S = {}, {}
    for r in v.execute("SELECT enlem,boylam,doz,asim,ariza,zaman FROM olcum"):
        i, j, de, db = kare(r["enlem"], r["boylam"]); K.setdefault((i, j), (de, db, []))[2].append(r)
    for x in v.execute("SELECT enlem,boylam,tur FROM suphe WHERE durum='açık'"):
        i, j, de, db = kare(x["enlem"], x["boylam"]); K.setdefault((i, j), (de, db, []))
        for a in (-1, 0, 1):
            for c in (-1, 0, 1):
                e = x["enlem"] + a * de; S.setdefault(kare(e, x["boylam"] + c * kare(e, 0)[3])[:2], set()).add(AD[x["tur"]])
    for (i, j), (de, db, R) in sorted(K.items()):
        g = [r for r in R if not r["ariza"]]; asim = any(r["asim"] for r in g); d = max((r["doz"] for r in g), default=None)
        if (i, j) in S: s = "Şüpheli"
        elif asim or (d or 0) >= 100: s = "Acil tahliye düzeyi"
        elif (d or 0) >= 25: s = "Yerleşime kapalı"
        elif (d or 0) >= 1: s = "Gıda ve su kısıtı"
        elif len(g) < EN_AZ: s = "Yetersiz ölçüm"
        elif d >= ADAY: s = "İzlenecek"
        else: s = "Yaşam alanı ön adayı"
        yield dict(arazi=f"K{i}_{j}", enlem=round((i + .5) * de, 6), boylam=round((j + .5) * db, 6), sinif=s, en_yuksek_doz=None if d is None else round(d, 3),
                   olcek_asimi=asim, olcum=len(g), bekleme_yili=None if asim or d is None or (i, j) in S else bekleme(d), suphe=", ".join(sorted(S.get((i, j), []))),
                   kutu=[j * db, i * de, (j + 1) * db, (i + 1) * de])


def web(depo, anahtarlar, yedek):
    class I(BaseHTTPRequestHandler):
        timeout = 15
        def yaz(s, kod, g, tur="application/json; charset=utf-8", ek=()):
            if not isinstance(g, bytes): g = (g if isinstance(g, str) else json.dumps(g, ensure_ascii=False)).encode()
            s.send_response(kod)
            for a, b in (("Content-Type", tur), ("Content-Length", str(len(g))), ("X-Content-Type-Options", "nosniff"), ("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'"), *ek): s.send_header(a, b)
            s.end_headers(); s.wfile.write(g)

        def do_GET(s):
            y = s.path.split("?")[0]
            if y == "/": return s.yaz(200, (STATIK / "index.html").read_bytes(), "text/html; charset=utf-8")
            v = depo.ac()
            try:
                if y == "/api/araziler.geojson":
                    return s.yaz(200, dict(type="FeatureCollection", uyari=UYARI, features=[dict(type="Feature", properties=a, geometry=dict(type="Polygon", coordinates=[[[q[0], q[1]], [q[2], q[1]], [q[2], q[3]], [q[0], q[3]], [q[0], q[1]]]])) for a in araziler(v) for q in [a.pop("kutu")]]))
                if y == "/api/supheler.geojson":
                    return s.yaz(200, dict(type="FeatureCollection", uyari=UYARI, features=[dict(type="Feature", properties=dict(id=x["id"], tur=AD[x["tur"]], zaman=x["zaman"], robot=x["robot"]), geometry=dict(type="Point", coordinates=[x["boylam"], x["enlem"]])) for x in v.execute("SELECT * FROM suphe WHERE durum='açık'")]))
                if y == "/api/araziler.csv":
                    f = io.StringIO(); w = csv.writer(f); al = ["arazi", "enlem", "boylam", "sinif", "en_yuksek_doz", "olcek_asimi", "olcum", "bekleme_yili", "suphe"]; w.writerow(al)
                    for a in araziler(v): w.writerow([a[k] for k in al])
                    return s.yaz(200, "\ufeff" + f.getvalue(), "text/csv; charset=utf-8", [("Content-Disposition", "attachment; filename=araziler.csv")])
                if y == "/api/durum":
                    R = [dict(r) for r in v.execute("SELECT robot, count(*) cerceve, max(alindi) son, max(sayac)-min(sayac)+1-count(*) kayip FROM cerceve GROUP BY robot")]
                    for r in R: r.update(dict(v.execute("SELECT o.enlem, o.boylam, o.doz, c.pil FROM olcum o JOIN cerceve c USING(robot,sayac) WHERE robot=? ORDER BY o.zaman DESC, o.id DESC LIMIT 1", (r["robot"],)).fetchone()))
                    return s.yaz(200, dict(surum=SURUM, simdi=int(time.time()), robotlar=R, red=v.execute("SELECT count(*) FROM red").fetchone()[0],
                                           kayit=[dict(x) for x in v.execute("SELECT * FROM cerceve ORDER BY alindi DESC, sayac DESC LIMIT 20")]))
                s.yaz(404, dict(hata="bulunamadı"))
            finally: v.close()

        def do_POST(s):
            n = s.headers.get("Content-Length", "")
            if s.path != "/api/cerceve" or not yedek: return s.yaz(404, dict(hata="bulunamadı"))
            if n != str(cerceve.CERCEVE): s.close_connection = True; return s.yaz(413, dict(hata="boyut"))
            r = depo.isle(anahtarlar, s.rfile.read(cerceve.CERCEVE), "yedek"); s.yaz({"yeni": 201, "yinelenen": 200, "red": 401}[r], dict(durum=r))
        def log_message(s, *a): pass
    return I


def dinle(depo, anahtarlar, akis, kanal):
    A = modem.Alici()
    def isle(L):
        for c, snr, kay in L: G.info("%s çerçeve: %s, SNR %.1f dB, kayma %+.0f Hz", kanal, depo.isle(anahtarlar, c, kanal, snr, kay), snr, kay)
    while (b := akis(8000)): isle(A.ekle(np.frombuffer(b, "<i2") / 32768))
    isle(A.bitir())


def main():
    p = argparse.ArgumentParser(description=__doc__); p.add_argument("--ayar", default="/etc/kurt1625/alici.toml")
    alt = p.add_subparsers(dest="is_"); alt.add_parser("calistir"); alt.add_parser("supheler")
    w = alt.add_parser("wav"); w.add_argument("dosya")
    t = alt.add_parser("temizle"); t.add_argument("id", type=int); t.add_argument("--uzman", required=True); t.add_argument("--belge", required=True)
    a = p.parse_args(); logging.basicConfig(level=logging.INFO, format="%(message)s"); A = ayar.oku(a.ayar); depo = Depo(A["istasyon"]["veritabani"])
    if a.is_ == "supheler":
        for x in depo.ac().execute("SELECT * FROM suphe WHERE durum='açık'"): print(x["id"], datetime.fromtimestamp(x["zaman"], timezone.utc).isoformat(), x["enlem"], x["boylam"], AD[x["tur"]], sep="\t")
        return
    if a.is_ == "temizle":
        if not a.uzman.strip() or not a.belge.strip(): p.error("uzman ve belge boş olamaz")
        with depo.ac() as v: n = v.execute("UPDATE suphe SET durum='kapalı',uzman=?,belge=?,kapanis=? WHERE id=? AND durum='açık'", (a.uzman, a.belge, datetime.now(timezone.utc).isoformat(), a.id)).rowcount
        print("kapatıldı" if n else "açık kayıt yok"); return
    K = {int(k): cerceve.anahtar_oku(y) for k, y in A["anahtarlar"].items()}
    if a.is_ == "wav":
        f = wave.open(a.dosya)
        if (f.getframerate(), f.getnchannels(), f.getsampwidth()) != (8000, 1, 2): raise SystemExit("8 kHz, tek kanal, 16 bit WAV gerekli")
        return dinle(depo, K, f.readframes, "wav")

    def hf(ad, cihaz):
        while True:
            try:
                q = subprocess.Popen(["arecord", "-q", "-D", cihaz, "-f", "S16_LE", "-r", "8000", "-c", "1", "-t", "raw"], stdout=subprocess.PIPE)
                dinle(depo, K, lambda n: q.stdout.read(2 * n), ad); q.wait()
            except Exception as h: G.error("%s: %s", ad, h)
            time.sleep(5)
    for ad, c in A.get("hf", {}).items(): threading.Thread(target=hf, args=(ad, c), daemon=True).start()
    s = A["istasyon"]; G.info("http://%s:%d, %d robot anahtarı", s["adres"], s["port"], len(K))
    ThreadingHTTPServer((s["adres"], s["port"]), web(depo, K, s.get("yedek_kanal", True))).serve_forever()


if __name__ == "__main__": main()
