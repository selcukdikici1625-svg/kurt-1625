"""Sürüş hizmetinin tamamı: sahte KURT-IO, sahte telsiz modem, sahte CAN. root gerekir (/run/kurt1625)."""
import json, os, pty, secrets, socket, struct, sys, tempfile, threading, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kurt1625 import cerceve, komut, surucu, surus
D = tempfile.mkdtemp(); os.makedirs("/run/kurt1625/nokta", exist_ok=True); a = secrets.token_bytes(32); open(D + "/k", "w").write(a.hex()); os.chmod(D + "/k", 0o600)
im, is_ = pty.openpty(); tm, ts = pty.openpty()
open(D + "/r.toml", "w").write(f'[robot]\nno=1\nanahtar="{D}/k"\nveri="{D}"\n[surus]\netkin=true\nio_port="{os.ttyname(is_)}"\ntelsiz_port="{os.ttyname(ts)}"\ncan="x"\n')
gercek = socket.socket; ca, cb = socket.socketpair(socket.AF_UNIX, socket.SOCK_DGRAM); cb.setblocking(False); ca.setblocking(False)
class Sahte:
    def bind(s, _): pass
    def send(s, b):
        try: ca.send(b)
        except BlockingIOError: pass
surucu.socket = type("m", (), {**{k: getattr(socket, k) for k in ("AF_UNIX", "SOCK_DGRAM", "SOCK_RAW", "AF_CAN", "CAN_RAW")}, "socket": staticmethod(lambda f, *k: Sahte() if f == socket.AF_CAN else gercek(f, *k))})
sys.argv = ["x", "--ayar", D + "/r.toml"]; threading.Thread(target=surucu.main, daemon=True).start(); time.sleep(.6)
c = gercek(socket.AF_UNIX, socket.SOCK_DGRAM); yol = "/run/kurt1625/surus.sock"; I = komut.Uc(a, 1, "istasyon", cerceve.Sayac(D + "/i")); hat = komut.Hat(); os.set_blocking(tm, False)
X, Y = np.meshgrid(np.arange(-8, 8, .1), np.arange(-8, 8, .1)); duz = np.c_[X.ravel(), Y.ravel(), 0 * X.ravel()]; np.save("/run/kurt1625/nokta/a.npy", duz)
son = {}; dur = {}
def yolla(**m): c.sendto(json.dumps(m).encode(), yol)
def don(s, zincir=True, insan=False, eg=(0, 0, 1000, 0), tus=None, nokta=False):
    t = time.time(); n = 0
    while time.time() - t < s:
        yolla(tur="poz", x=0, y=0, yon=0); yolla(tur="zincir", kapali=zincir); yolla(tur="insan", var=insan)
        if nokta and n == 0: yolla(tur="nokta", dosya="/run/kurt1625/nokta/a.npy")
        if n % 4 == 0 and eg: g = f"$K,{n % 256},5,{eg[0]},{eg[1]},{eg[2]},{eg[3]}"; x = 0; [x := x ^ b for b in g[1:].encode()]; os.write(im, f"{g}*{x:02X}\r\n".encode())
        try:
            for q in hat.ekle(os.read(tm, 4096)): dur.update(I.durum_ac(q) or {})
        except BlockingIOError: pass
        if tus and I.soru: os.write(tm, hat.sar(I.komut(*tus)))
        while True:
            try: k, _, v = struct.unpack("=IB3x8s", cb.recv(16)); son[k] = struct.unpack("<i", v[:4])[0]
            except BlockingIOError: break
        n += 1; time.sleep(.05)
    return son.get(0x201), son.get(0x202)
ad = {v: k for k, v in surus.D.items()}
assert don(1.2, nokta=True) == (0, 0) and ad[dur["durum"]] == "BEKLE"; r = don(1, tus=("sur", 50, 0)); assert r[0] == r[1] == 400, r
r = don(.8, tus=("sur", 0, 50)); assert r[0] < 0 < r[1]; assert don(1) == (0, 0)                        # komut kesilince durur
don(.6, tus=("sur", 50, 0)); assert don(.5, tus=("sur", 50, 0), insan=True) == (0, 0); assert don(.5, zincir=False, tus=("sur", 50, 0)) == (0, 0)
don(.6); yolla(tur="gorev", hedefler=[[5, 0]]); r = don(1); assert min(r) > 200, r; don(.3, tus=("dur",)); assert don(.6) == (0, 0)
yolla(tur="gorev", hedefler=[[5, 0]]); don(.6); assert don(1.6, eg=None) == (0, 0)                     # kart susarsa durur
don(1); os.write(tm, secrets.token_bytes(3000)); don(.5); assert don(.5, tus=("sur", 50, 0))[0] == 400  # telsizde çöp veri
don(12, eg=(-1000, 0, 30, 1)); assert ad[dur["durum"]] == "DOGRULUYOR" and son[0x204] > 100 and son[0x203] == 0, (dur, son)
print("hizmet denemesi tamam: sürme, kopma, insan, acil durdurma, sensör susması, çöp veri, doğrulma")
