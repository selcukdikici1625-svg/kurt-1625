import os, sys, time, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kurt1625 import kanal, modem
from concurrent.futures import ProcessPoolExecutor
import json
def dene(a):
    k, snr, t = a; r = np.random.default_rng(1000 * t + 7); c = r.bytes(128)
    x = np.r_[np.zeros(r.integers(2000, 20000)), modem.tonla(c), np.zeros(3000)]
    y = kanal.gecir(x, snr, k, r.uniform(-60, 60), t)
    return a[:2], any(b == c for b, *_ in (lambda A: A.ekle(y) + A.bitir())(modem.Alici()))
if __name__ == "__main__":
    # sönüm gücü denetimi
    for k in kanal.KOSUL:
        g = [np.mean(kanal.gecir(np.sin(np.arange(60*8000)*1.1), 90, k, 0, t)**2) for t in range(12)]; print(k, "ortalama güç", round(float(np.mean(g))/.5, 2))
    c = os.urandom(128); t = time.time(); A = modem.Alici(); x = modem.tonla(c); print("çerçeve", len(x)/8000, "s"); assert [q[0] for q in A.ekle(x) + A.bitir()] == [c] and time.time() - t < 20
    for b in range(8):                                       # gürültüsüz ses, rastgele başlangıç
        A = modem.Alici(); z = np.r_[np.zeros(1000 + 777 * b), x, np.zeros(500)]; assert [q[0] for q in A.ekle(z) + A.bitir()] == [c], b
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    S = {None: [-14,-12,-11,-10,-9,-8], "orta": [-12,-10,-8,-6,-4,-2,0], "kotu": [-12,-10,-8,-6,-4,-2,0]}
    if n <= 6: S = {None: [-9, 30], "orta": [0, 30], "kotu": [-2]}
    is_ = [(k, s, t) for k in S for s in S[k] for t in range(n)]; R = {}
    with ProcessPoolExecutor(2) as p:
        for a, ok in p.map(dene, is_, chunksize=4): R.setdefault(a, []).append(ok)
    for (k, s), v in R.items(): print(k or "gauss", s, "dB:", f"{sum(v)}/{len(v)}")
    json.dump([[k or "gauss", s, sum(v), len(v)] for (k, s), v in R.items()], open("/tmp/modem.json", "w"))
    if n <= 6: assert all(sum(v) >= len(v) - 1 for v in R.values()); print("modem testi tamam")
