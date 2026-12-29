"""gpsd'den konum okuyup robot soketine yollar."""
import argparse, json, logging, socket, time


def cevir(m):
    if m.get("class") != "TPV" or m.get("mode", 0) < 2 or "lat" not in m: return None
    h = max(m.get("epx", 99), m.get("epy", 99)) / 5                 # yatay hatadan yaklaşık HDOP
    return {"tur": "konum", "enlem": m["lat"], "boylam": m["lon"], "hdop": round(h, 1)}


def main():
    p = argparse.ArgumentParser(description=__doc__); p.add_argument("--soket", default="/run/kurt1625/olcum.sock"); a = p.parse_args()
    c = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
    while True:
        try:
            with socket.create_connection(("127.0.0.1", 2947), 10) as s:
                s.sendall(b'?WATCH={"enable":true,"json":true}\n')
                for l in s.makefile():
                    k = cevir(json.loads(l))
                    if k: c.sendto(json.dumps(k).encode(), a.soket)
        except (OSError, ValueError) as h: logging.warning("gpsd: %s", h); time.sleep(3)


if __name__ == "__main__": main()
