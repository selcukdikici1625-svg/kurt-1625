"""Robot tarafı: ölçüm toplar, sıraya alır, şifreler ve HF telsizle yollar.

Sensör süreçleri /run/kurt1625/olcum.sock adresine JSON satırı yollar:
  {"tur":"konum","enlem":..,"boylam":..,"hdop":..}  {"tur":"gama","doz":..,"olcek_asimi":false,"ariza":false}
  {"tur":"suphe","sinif":"mayin"}                   {"tur":"pil","yuzde":87}
Bu program robotu sürmez; sürüş surucu.py'dedir. Güvenlik devresi ikisinden de bağımsızdır.
"""
import argparse, json, logging, math, os, shutil, socket, sqlite3, subprocess, threading, time, urllib.request, wave
import numpy as np
from . import ayar, cerceve, frekans, komut, modem
G = logging.getLogger("kurt-robot")


class Sira:
    """Diskteki gönderim sırası. Şüpheli noktalar öne geçer."""
    def __init__(s, yol):
        s.k = threading.Lock(); s.vt = sqlite3.connect(yol, check_same_thread=False)
        s.vt.execute("PRAGMA journal_mode=WAL")
        s.vt.execute("CREATE TABLE IF NOT EXISTS sira(id INTEGER PRIMARY KEY, zaman INT, enlem REAL, boylam REAL, doz REAL, suphe TEXT, asim INT, ariza INT, gitti INT DEFAULT 0)")
        s.vt.commit()

    def koy(s, o):
        with s.k, s.vt: s.vt.execute("INSERT INTO sira(zaman,enlem,boylam,doz,suphe,asim,ariza) VALUES(?,?,?,?,?,?,?)",
                                     (int(o.zaman), o.enlem, o.boylam, o.doz, ",".join(o.supheler), o.olcek_asimi, o.ariza))

    def bekleyen(s):
        with s.k: return s.vt.execute("SELECT count(*), max(suphe<>'') FROM sira WHERE gitti=0").fetchone()

    def al(s):
        """Bir çerçeveye aday ölçümler, zaman sırasıyla."""
        with s.k:
            t = s.vt.execute("SELECT min(id) FROM sira WHERE gitti=0 AND suphe<>''").fetchone()[0]
            r = s.vt.execute("SELECT id,zaman,enlem,boylam,doz,suphe,asim,ariza FROM sira WHERE gitti=0 AND id>=? ORDER BY id LIMIT ?",
                             (t or 0, cerceve.EN_COK)).fetchall()
        return [x[0] for x in r], [cerceve.Olcum(x[1], x[2], x[3], x[4], tuple(filter(None, x[5].split(","))), bool(x[6]), bool(x[7])) for x in r]

    def gitti(s, idler):
        with s.k, s.vt: s.vt.executemany("UPDATE sira SET gitti=1 WHERE id=?", [(i,) for i in idler])


class Toplayici:
    """Konum ve dozu birleştirir; yol, zaman veya şüphe koşuluyla ölçüm üretir."""
    def __init__(s, sira, adim_m=10, adim_s=30, en_cok_hdop=5):
        s.sira, s.adim_m, s.adim_s, s.hd = sira, adim_m, adim_s, en_cok_hdop
        s.konum = s.gama = s.son = None; s.suphe = set(); s.pil = 0

    def al(s, m, t):
        tur = m.get("tur")
        if tur == "konum": s.konum = (t, float(m["enlem"]), float(m["boylam"]), float(m["hdop"]))
        elif tur == "gama": s.gama = (t, float(m["doz"]), bool(m.get("olcek_asimi")), bool(m.get("ariza")))
        elif tur == "pil": s.pil = int(m["yuzde"])
        elif tur == "suphe":
            if m["sinif"] not in cerceve.SUPHE: raise ValueError("bilinmeyen şüphe")
            s.suphe.add(m["sinif"])
        else: raise ValueError("bilinmeyen tür")
        return s._bak(t)

    def _bak(s, t):
        if not s.konum or t - s.konum[0] > 5 or s.konum[3] > s.hd: return None
        _, e, b, _ = s.konum
        if s.gama and t - s.gama[0] <= 5: doz, asim, ariza = s.gama[1:]
        else: doz, asim, ariza = 0., False, True               # eski doz asla yeni gibi yollanmaz
        if s.son and not s.suphe:
            y = math.hypot(e - s.son[1], (b - s.son[2]) * math.cos(math.radians(e))) * 111320
            if y < s.adim_m and t - s.son[0] < s.adim_s: return None
        elif s.son is None and not s.gama and not s.suphe: return None
        o = cerceve.Olcum(int(t), e, b, doz, tuple(sorted(s.suphe)), asim, ariza)
        s.sira.koy(o); s.son = (t, e, b); s.suphe.clear()
        return o


def cerceve_hazirla(sira, sayac, anahtar, no, pil):
    idler, o = sira.al()
    if not o: return None
    acik, n = cerceve.paketle(o, pil)
    return idler[:n], cerceve.sifrele(anahtar, no, sayac.al(), acik)


class Telsiz:
    """Hamlib (rigctl) ile frekans ve bas-konuş, ALSA (aplay) ile ses."""
    def __init__(s, t): s.t = t; s.f = ayar.frekans_denetle(t)

    def _rig(s, *k): subprocess.run(["rigctl", "-m", str(s.t["hamlib_model"]), "-r", s.t["seri_port"], *map(str, k)], check=True, timeout=10, stdout=subprocess.DEVNULL)

    def yolla(s, c, enlem, boylam):
        ses = (modem.tonla(c) * 32767 * s.t.get("ses_seviyesi", .5)).astype("<i2").tobytes()
        for f in frekans.sirala(s.f, enlem, boylam, time.time())[:s.t.get("tekrar", 2)]:   # aynı çerçeve, iki frekans
            s._rig("F", int(f * 1000)); s._rig("M", "PKTUSB", 2400); s._rig("L", "RFPOWER", round(s.t["guc_w"] / s.t["telsiz_tam_guc_w"], 3))
            try:
                s._rig("T", 1); time.sleep(.3)
                subprocess.run(["aplay", "-q", "-D", s.t["ses_aygiti"], "-f", "S16_LE", "-r", "8000", "-c", "1"], input=ses, check=True, timeout=40)
            finally: s._rig("T", 0)


class WavVerici:
    """Deneme: yayını dosyaya yazar, antene hiçbir şey vermez."""
    def __init__(s, yol): s.w = wave.open(yol, "wb"); s.w.setnchannels(1); s.w.setsampwidth(2); s.w.setframerate(8000)
    def yolla(s, c, *_): s.w.writeframes((np.r_[np.zeros(4000), modem.tonla(c), np.zeros(4000)] * 12000).astype("<i2").tobytes())


def yedek_yolla(url, c):
    """4G/uydu yedeği: aynı şifreli çerçeve HTTPS ile gider. Alıcı yinelenen sayaçları ayıklar."""
    r = urllib.request.Request(url, c, {"Content-Type": "application/octet-stream"})
    with urllib.request.urlopen(r, timeout=10) as y: return y.status in (200, 201)


def yerel(o, e, b):
    """Enlem/boylamı başlangıç noktasına göre metreye çevirir (doğu x, kuzey y)."""
    return (b - o[1]) * 111320 * math.cos(math.radians(o[0])), (e - o[0]) * 111320


def hf_komut_dinle(t, ana, no, son_yol, baslangic, soket="/run/kurt1625/surus.sock"):
    """Uzaktan gelen DUR, DEVAM ve hedef komutları. Yalnız doğrulanmış ve 15 dakikadan yeni komut iletilir."""
    son = int(open(son_yol).read()) if os.path.exists(son_yol) else 0; c = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
    while True:
        try:
            q = subprocess.Popen(["arecord", "-q", "-D", t["ses_aygiti"], "-f", "S16_LE", "-r", "8000", "-c", "1", "-t", "raw"], stdout=subprocess.PIPE); A = modem.Alici()
            while (b := q.stdout.read(16000)):
                for p, snr, _ in A.ekle(np.frombuffer(b[:len(b) // 2 * 2], "<i2") / 32768):
                    k, yeni = komut.hf_ac(ana, no, p, time.time(), son)
                    if yeni != son:
                        son = yeni
                        with open(son_yol, "w") as f: f.write(str(son)); f.flush(); os.fsync(f.fileno())
                    if not k: continue
                    G.info("HF komutu: %s", k["tur"])
                    if k["tur"] == "hedef":
                        if not baslangic: G.warning("başlangıç noktası ayarlı değil, hedef yok sayıldı"); continue
                        m = {"tur": "gorev", "hedefler": [yerel(baslangic, *h) for h in k["hedefler"]]}
                    else: m = {"tur": k["tur"]}
                    c.sendto(json.dumps(m).encode(), soket)
            q.wait()
        except Exception as h: G.error("HF komut: %s", h)
        time.sleep(5)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--ayar", default="/etc/kurt1625/robot.toml"); p.add_argument("--wav", help="yayın yerine ses dosyası")
    a = p.parse_args(); logging.basicConfig(level=logging.INFO, format="%(message)s")
    A = ayar.oku(a.ayar); no = A["robot"]["no"]; veri = A["robot"].get("veri", "/var/lib/kurt1625")
    if not 1 <= no <= 255: raise SystemExit("robot no 1-255 olmalı")
    anahtar = cerceve.anahtar_oku(A["robot"]["anahtar"])
    verici = WavVerici(a.wav) if a.wav else Telsiz(A["telsiz"]) if A["telsiz"].get("etkin") else None
    sira = Sira(f"{veri}/sira.db"); T = Toplayici(sira, A["olcum"]["adim_m"], A["olcum"]["adim_s"])
    yol = A["robot"].get("soket", "/run/kurt1625/olcum.sock")
    if os.path.exists(yol): os.unlink(yol)
    sk = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM); sk.bind(yol); os.chmod(yol, 0o660)

    def gonderici():
        sayac = cerceve.Sayac(f"{veri}/sayac.db"); son = time.time()
        while True:
            time.sleep(1); n, acil = sira.bekleyen()
            if not n or not (acil or n >= cerceve.EN_COK or time.time() - son > A["olcum"].get("en_gec_s", 600)): continue
            try:
                idler, c = cerceve_hazirla(sira, sayac, anahtar, no, T.pil); oldu = False
                if verici: verici.yolla(c, T.konum[1] if T.konum else 39, T.konum[2] if T.konum else 35); oldu = True
                if A.get("yedek", {}).get("url"):
                    try: oldu = yedek_yolla(A["yedek"]["url"], c) or oldu
                    except OSError as h: G.warning("yedek kanal: %s", h)
                if oldu: sira.gitti(idler); son = time.time(); G.info("%d ölçüm yollandı", len(idler))
                else: time.sleep(30)
            except Exception as h: G.error("gönderim: %s", h); time.sleep(15)
    if verici or A.get("yedek", {}).get("url"): threading.Thread(target=gonderici, daemon=True).start()
    else: G.warning("gönderim kanalı yok: ölçümler yalnız diskte birikir")
    if A["telsiz"].get("komut_dinle"): threading.Thread(target=hf_komut_dinle, args=(A["telsiz"], anahtar, no, f"{veri}/hf_komut_son", A["robot"].get("baslangic")), daemon=True).start()
    if shutil.which("systemd-notify") and os.environ.get("NOTIFY_SOCKET"): subprocess.run(["systemd-notify", "--ready"])
    G.info("hazır: robot %d, verici %s", no, "açık" if verici else "KAPALI")
    while True:
        try: T.al(json.loads(sk.recv(4096)), time.time())
        except (ValueError, KeyError, TypeError) as h: G.warning("geçersiz sensör iletisi: %s", h)


if __name__ == "__main__": main()
