"""KURT 1625 sürüş hizmeti: sensörleri okur, kararı surus.py'ye sorar, motor ve kol hedefini CAN'a yazar.

Girdi  /run/kurt1625/surus.sock (JSON veri paketi):
  {"tur":"poz","x":..,"y":..,"yon":..}            yerel metre, radyan (konum birleştirici)
  {"tur":"nokta","dosya":"/run/kurt1625/nokta/..npy"}  lidar/stereo noktaları, yerel eksende (n,3)
  {"tur":"sonar","x":..,"y":..}  {"tur":"insan","var":true}  {"tur":"pil","yuzde":..}
  {"tur":"mayin","x":..,"y":..}  {"tur":"zincir","kapali":true}   (güvenlik rölesinin izleme kontağı)
  {"tur":"gorev","hedefler":[[x,y],..]}            HF'den gelen hedefler, yerel metreye çevrilmiş
KURT-IO (RS-485) ve 868 MHz telsiz modem doğrudan buradan okunur.
Çıktı  CAN: 0x201/0x202 sol/sağ palet hızı, 0x203/0x204 kol açısı (3B modelde -x / +x yanı) (little-endian int32: mm/s, 0,01 derece).
Sürücülerde bu PDO eşlemesi ve 200 ms kalp atışı zaman aşımı devreye almada ayarlanmalıdır.
"""
import argparse, json, logging, math, os, select, socket, struct, subprocess, time
import numpy as np
from . import ayar, cerceve, komut, surus
G = logging.getLogger("kurt-surus"); IZ = .82         # m, palet ekseni arası


def io_coz(l):
    """KURT-IO satırı -> (darbe, (ax, ay, az, devrik)). Bozuk satırda ValueError."""
    g, c = l.strip().rsplit("*", 1); x = 0
    if g[:3] != "$K,": raise ValueError("başlık")
    for h in g[1:].encode(): x ^= h
    if x != int(c, 16): raise ValueError("sağlama")
    _, sira, d, ax, ay, az, dur = g.split(","); return int(d), (int(ax), int(ay), int(az), {"0": False, "1": True}.get(dur))


def seri(port, hiz):
    subprocess.run(["stty", "-F", port, str(hiz), "raw", "-echo"], check=True); return os.open(port, os.O_RDWR | os.O_NONBLOCK)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("--ayar", default="/etc/kurt1625/robot.toml"); a = p.parse_args(); logging.basicConfig(level=logging.INFO, format="%(message)s")
    A = ayar.oku(a.ayar); Y = A["surus"]; no = A["robot"]["no"]; veri = A["robot"].get("veri", "/var/lib/kurt1625"); ana = cerceve.anahtar_oku(A["robot"]["anahtar"])
    if not Y.get("etkin"): raise SystemExit("Sürüş kapalı: devreye alma denetimi bitince robot.toml [surus] etkin = true yapın.")
    son_yol = f"{veri}/komut_son"; son = int(open(son_yol).read()) if os.path.exists(son_yol) else 0
    uc = komut.Uc(ana, no, "robot", cerceve.Sayac(f"{veri}/durum_sayac.db"), son); S = surus.Surus(Y.get("otomatik_dogrulma", True), min(1.2, Y.get("en_hiz", .8)))
    io, tel = seri(Y["io_port"], 38400), seri(Y["telsiz_port"], Y.get("telsiz_hiz", 57600))
    can = socket.socket(socket.AF_CAN, socket.SOCK_RAW, socket.CAN_RAW); can.bind((Y["can"],)); sk = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM); yol = "/run/kurt1625/surus.sock"
    if os.path.exists(yol): os.unlink(yol)
    sk.bind(yol); os.chmod(yol, 0o660); hat = komut.Hat(); it = b""
    poz = eg = zincir = insan = None; pil = 0; t_d = t_a = yazilan = time.monotonic(); v = 0.
    def yaz(kimlik, n): can.send(struct.pack("=IB3x8s", kimlik, 4, struct.pack("<i", n)))
    while True:
        t = time.monotonic()
        for f in select.select([io, tel, sk], [], [], max(0, t_a + .05 - t))[0]:
            try:
                if f == io:
                    it = (it + os.read(io, 512))[-1024:]
                    *L, it = it.split(b"\n")
                    for l in L: eg = (t, io_coz(l.decode("ascii"))[1])
                elif f == tel:
                    for q in hat.ekle(os.read(tel, 512)):
                        k = uc.komut_ac(q, t)
                        if k: S.komut_al(k, t)
                else:
                    m = json.loads(sk.recv(65536)); r = m["tur"]
                    if r == "poz": poz = (t, float(m["x"]), float(m["y"]), float(m["yon"]))
                    elif r == "nokta" and poz:
                        from .engel import Harita
                        S.h = S.h or Harita(poz[1], poz[2]); d = os.path.realpath(m["dosya"])
                        if d.startswith("/run/kurt1625/nokta/"): S.h.ekle(np.load(d, allow_pickle=False), poz[1], poz[2], t)
                    elif r == "sonar" and S.h: S.h.sonar_ekle(float(m["x"]), float(m["y"]), t)
                    elif r == "mayin" and S.h: S.h.yasak.append((float(m["x"]), float(m["y"])))
                    elif r == "insan": insan = (t, bool(m["var"]))
                    elif r == "zincir": zincir = (t, bool(m["kapali"]))
                    elif r == "pil": pil = int(m["yuzde"])
                    elif r == "gorev": S.komut_al(dict(tur="hedef", hedefler=[tuple(map(float, h)) for h in m["hedefler"]]), t)
                    elif r in ("dur", "devam"): S.komut_al(dict(tur=r), t)
            except (ValueError, KeyError, TypeError, UnicodeDecodeError, OSError) as h: G.warning("okunamayan veri: %s", h)
        t = time.monotonic()
        if t - t_a < .05: continue
        t_a = t; taze = lambda k, s: k is not None and t - k[0] < s
        if not poz: x = y = yon = 0.
        else: _, x, y, yon = poz
        # Susan sensör güvenli tarafta sayılır: zincir açık, eğim arızalı, insan var
        eski = S.d; c = S.adim(t, x, y, yon, eg[1] if taze(eg, 1.) else (0, 0, 0, None), taze(zincir, .5) and zincir[1], not taze(insan, 1.) or insan[1], taze(poz, .5))
        if S.d != eski: G.info("%s -> %s %s", eski, S.d, S.not_)
        v = c["v"]; yaz(0x201, round((v - c["w"] * IZ / 2) * 1000)); yaz(0x202, round((v + c["w"] * IZ / 2) * 1000)); yaz(0x203, round(c["sol"] * 100)); yaz(0x204, round(c["sag"] * 100))
        if t - t_d >= .5:
            t_d = t; ax, ay, az, dv = eg[1] if eg else (0, 0, 1000, None)
            q = uc.durum(t, surus.D[S.d], pil, v, math.degrees(math.atan2(ax, az)), math.degrees(math.atan2(ay, az)), "engel" in S.not_, S.d == "ACIL", bool(insan and insan[1]))
            try: os.write(tel, hat.sar(q))
            except BlockingIOError: pass
            if uc.son != son:
                son = uc.son; g = son_yol + ".yeni"
                with open(g, "w") as f: f.write(str(son)); f.flush(); os.fsync(f.fileno())
                os.replace(g, son_yol)


if __name__ == "__main__": main()
