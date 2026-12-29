"""İstasyon kumandası (868 MHz). Klavye: w a s d sür, boşluk dur, g göreve devam, k doğrul, i doğrulmayı iptal, q çık.

Tuş bırakılınca komut kesilir ve robot yarım saniyede durur. Uzaktaki robot için: --hf dosya.wav ile komut sesi üretilir.
"""
import argparse, os, select, sys, termios, time, tty, wave
import numpy as np
from . import cerceve, komut, modem, surus
from .surucu import seri
AD = {v: k for k, v in surus.D.items()}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("robot", type=int); p.add_argument("--anahtar", required=True); p.add_argument("--port", default="/dev/ttyUSB0"); p.add_argument("--hiz", type=int, default=57600)
    p.add_argument("--veri", default="/var/lib/kurt1625"); p.add_argument("--hf", metavar="WAV"); p.add_argument("--komut", choices=("dur", "devam", "hedef")); p.add_argument("--hedef", nargs="*", default=[], metavar="ENLEM,BOYLAM")
    a = p.parse_args(); ana = cerceve.anahtar_oku(a.anahtar)
    if a.hf:
        if not a.komut: p.error("--komut gerekli")
        c = komut.hf_paketle(ana, a.robot, cerceve.Sayac(f"{a.veri}/hf_komut_{a.robot}.db"), a.komut, time.time(), [tuple(map(float, h.split(","))) for h in a.hedef])
        with wave.open(a.hf, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000); w.writeframes((np.r_[np.zeros(4000), modem.tonla(c), np.zeros(4000)] * 12000).astype("<i2").tobytes())
        print(a.hf); return
    uc = komut.Uc(ana, a.robot, "istasyon", cerceve.Sayac(f"{a.veri}/komut_{a.robot}.db")); f = seri(a.port, a.hiz); hat = komut.Hat(); eski = termios.tcgetattr(0); son = 0; tus = ""; t_tus = 0
    SUR = {"w": (60, 0), "s": (-40, 0), "a": (0, 60), "d": (0, -60)}; TEK = {" ": "dur", "g": "devam", "k": "dogrult", "i": "dogrult_iptal"}
    try:
        tty.setcbreak(0)
        while True:
            for h in select.select([0, f], [], [], .05)[0]:
                if h == f:
                    for q in hat.ekle(os.read(f, 512)):
                        d = uc.durum_ac(q)
                        if d: print(f"\r{AD.get(d['durum'], '?'):<16} pil %{d['pil']} hız {d['hiz']:+.2f} m/s yatış {d['yatis']:+.0f}° {'ENGEL ' if d['engel'] else ''}{'İNSAN ' if d['insan'] else ''}{'ACİL' if d['acil'] else ''}\033[K", end="", flush=True)
                else: tus = sys.stdin.read(1); t_tus = time.monotonic()
            t = time.monotonic()
            if tus == "q": return
            if uc.soru is None: continue
            if tus in TEK:
                for _ in range(3): os.write(f, hat.sar(uc.komut(TEK[tus])))
                tus = ""
            elif tus in SUR and t - t_tus < .55 and t - son >= .1: son = t; os.write(f, hat.sar(uc.komut("sur", *SUR[tus])))
    finally: termios.tcsetattr(0, termios.TCSADRAIN, eski)


if __name__ == "__main__": main()
