"""Seri porttan gama dedektörü okur. Beklenen satır: 'CPM,uSv/h,durum' (durum: OK, ASIM, ARIZA).

Dedektörünüzün protokolü farklıysa yalnız coz() işlevini değiştirin.
"""
import argparse, json, logging, os, socket, subprocess, time


def coz(l):
    _, d, s = l.strip().split(","); d = float(d)
    if not 0 <= d < 1e7 or s not in ("OK", "ASIM", "ARIZA"): raise ValueError(l)
    return {"tur": "gama", "doz": d, "olcek_asimi": s == "ASIM", "ariza": s == "ARIZA"}


def main():
    p = argparse.ArgumentParser(description=__doc__); p.add_argument("port"); p.add_argument("--hiz", default="115200"); p.add_argument("--soket", default="/run/kurt1625/olcum.sock")
    a = p.parse_args(); c = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
    while True:
        try:
            subprocess.run(["stty", "-F", a.port, a.hiz, "raw", "-echo"], check=True)
            with open(a.port, "r", encoding="ascii", errors="replace") as f:
                for l in f:
                    try: c.sendto(json.dumps(coz(l)).encode(), a.soket)
                    except ValueError: logging.warning("gama: okunamayan satır")
        except (OSError, subprocess.CalledProcessError) as h: logging.warning("gama: %s", h)
        time.sleep(3)


if __name__ == "__main__": main()
