"""Engel haritası, çevresinden dolanan yol planı ve yol izleme.

Lidar ve stereo kamera noktaları (robotun yerel metre ekseninde x, y, z) 20 cm'lik karelere işlenir.
Kare içi veya komşu kareyle yükseklik farkı TIRMAN'ı aşarsa engeldir; altındaysa robot üstünden yavaşça geçer.
Alçalan zemin (çukur, hendek) da aynı ölçüyle engeldir. Ultrasonik ölçüm, lidarın göremediği cam ve suyu ekler.
Mayın kuşkusu işaretli noktalara YASAK_M'den fazla yaklaşılmaz.
"""
import heapq, math, time
import numpy as np
from scipy import ndimage
KARE = .20; N = 160                                 # 32 x 32 m, robotla kayan pencere
TIRMAN = .15                                        # m; üstünden geçilecek en yüksek basamak
YARICAP = 1.12                                      # m; robot (1,6 x 1,25 m) yerinde dönerken süpürdüğü daire + pay
YASAK_M = 6.0
UNUT = 20.0                                         # s; yeniden görülmeyen engel silinir (yalnız görüş içindeyse)


class Harita:
    def __init__(s, x=0., y=0.):
        s.i0, s.j0 = round(x / KARE) - N // 2, round(y / KARE) - N // 2
        s.alt = np.full((N, N), np.inf); s.ust = np.full((N, N), -np.inf); s.t = np.zeros((N, N)); s.sonar = np.zeros((N, N)); s.say = np.zeros((N, N)); s.yasak = []

    def _kaydir(s, x, y):
        i, j = round(x / KARE) - N // 2, round(y / KARE) - N // 2; di, dj = i - s.i0, j - s.j0
        if max(abs(di), abs(dj)) < N // 8: return
        for ad, bos in (("alt", np.inf), ("ust", -np.inf), ("t", 0), ("sonar", 0), ("say", 0)):
            e = getattr(s, ad); y_ = np.full((N, N), bos, float)
            a, b = slice(max(0, -di), min(N, N - di)), slice(max(0, -dj), min(N, N - dj))
            if a.stop > a.start and b.stop > b.start: y_[a, b] = e[a.start + di:a.stop + di, b.start + dj:b.stop + dj]
            setattr(s, ad, y_)
        s.i0, s.j0 = i, j

    def yer(s, x, y): return np.floor(np.asarray(x) / KARE).astype(int) - s.i0, np.floor(np.asarray(y) / KARE).astype(int) - s.j0

    def ekle(s, nokta, x, y, t):
        """nokta: (n,3) dizi. Her taramada görülen karelerin eski yüksekliği yenilenir."""
        s._kaydir(x, y); p = np.asarray(nokta, float).reshape(-1, 3); i, j = s.yer(p[:, 0], p[:, 1])
        k = (i >= 0) & (i < N) & (j >= 0) & (j < N) & np.isfinite(p[:, 2]); i, j, z = i[k], j[k], p[k, 2]
        a = np.full((N, N), np.inf); u = np.full((N, N), -np.inf); np.minimum.at(a, (i, j), z); np.maximum.at(u, (i, j), z)
        # Lidar gürültüsü düz yeri engel göstermesin: kare içi fark küçükse uçlar yerine ortalama alınır
        n = np.zeros((N, N)); top = np.zeros((N, N)); np.add.at(n, (i, j), 1); np.add.at(top, (i, j), z)
        g = np.isfinite(a); o = np.divide(top, n, out=np.zeros((N, N)), where=n > 0); duz = g & (u - a < TIRMAN + .01); a[duz] = u[duz] = o[duz]
        # Yeni uç değer hemen, eskisi yavaş yavaş silinerek işlenir: tek ölçüm gürültüsü birikmez
        A, U = np.where(np.isfinite(s.alt), s.alt, a), np.where(np.isfinite(s.ust), s.ust, u)
        s.alt[g] = np.where(duz, .7 * A + .3 * a, np.minimum(a, .7 * A + .3 * a))[g]; s.ust[g] = np.where(duz, .7 * U + .3 * u, np.maximum(u, .7 * U + .3 * u))[g]; s.t[g] = t
        # Sınıra yakın bir engel iki taramada görülmeli; açıkça yüksek olan (iki kat) hemen sayılır
        b = np.isfinite(s.alt); m = np.ones((3, 3), bool)
        f = ndimage.maximum_filter(np.where(b, s.ust, -1e6), footprint=m) - ndimage.minimum_filter(np.where(b, s.alt, 1e6), footprint=m)
        yak = ndimage.binary_dilation(g, m) & b; s.say = np.where(yak, np.clip(s.say + np.where(f > 2 * TIRMAN, 3, np.where(f > TIRMAN, 1, -1)), 0, 6), s.say)

    def sonar_ekle(s, x, y, t):
        i, j = s.yer(x, y)
        if 0 <= i < N and 0 <= j < N: s.sonar[i, j] = t

    def engel(s, t):
        e = (s.say >= 2) | ((s.sonar > 0) & (t - s.sonar < UNUT))
        X = (np.arange(N) + s.i0 + .5) * KARE; Y = (np.arange(N) + s.j0 + .5) * KARE
        for x, y in s.yasak: e |= (X[:, None] - x) ** 2 + (Y[None] - y) ** 2 < (YASAK_M - YARICAP) ** 2
        return e

    def uzaklik(s, t): return ndimage.distance_transform_edt(~s.engel(t)) * KARE


def planla(h, bas, hedef, t):
    """A*. Engele YARICAP'tan yakın geçmez; yakın geçişi pahalı sayar. Yol [(x,y),..] veya None."""
    d = h.uzaklik(t); serbest = d > YARICAP; maliyet = 1 + 1.5 * np.clip((YARICAP + .8 - d) / .8, 0, 1) + .3 * ~np.isfinite(h.alt)
    (i, j), (a, b) = (tuple(int(v) for v in h.yer(*p)) for p in (bas, hedef))
    if not (0 <= a < N and 0 <= b < N):             # uzak hedef: pencere kenarındaki ara nokta
        u = math.hypot(a - i, b - j); m = (N // 2 - 6) / u; a, b = int(i + (a - i) * m), int(j + (b - j) * m); a, b = max(2, min(N - 3, a)), max(2, min(N - 3, b))
    if not serbest[a, b]:
        ii, jj = np.nonzero(serbest); k = ((ii - a) ** 2 + (jj - b) ** 2)
        if not len(k) or k.min() > (4 / KARE) ** 2: return None
        a, b = int(ii[k.argmin()]), int(jj[k.argmin()])
    if not serbest[i, j]:                            # kenarda başladıysa en yakın serbest kareye kadar izin ver
        yer = np.hypot(np.arange(N)[:, None] - i, np.arange(N)[None] - j) * KARE < .8; serbest |= yer & (d > .75)
        if not serbest[i, j]: return None
    S, M = serbest.tolist(), maliyet.tolist(); g = {(i, j): 0.}; once = {}; q = [(0., i, j)]; kapali = set()
    while q:
        _, i, j = heapq.heappop(q)
        if (i, j) in kapali: continue
        if (i, j) == (a, b): break
        kapali.add((i, j)); g0 = g[i, j]
        for di, dj, u in ((1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.4142), (1, -1, 1.4142), (-1, 1, 1.4142), (-1, -1, 1.4142)):
            c, e = i + di, j + dj
            if 0 <= c < N and 0 <= e < N and S[c][e]:
                w = g0 + u * M[c][e]
                if w < g.get((c, e), 1e9): g[c, e] = w; once[c, e] = (i, j); heapq.heappush(q, (w + math.hypot(a - c, b - e), c, e))
    else: return None
    y = [(a, b)]
    while y[-1] in once: y.append(once[y[-1]])
    return [((i + h.i0 + .5) * KARE, (j + h.j0 + .5) * KARE) for i, j in y[::-1]]


def izle(yol, x, y, yon, en_hiz=.8):
    """(hız m/s, dönüş rad/s, kalan yol). Yöne 25 dereceden çok kaçıksa önce yerinde döner."""
    if not yol: return 0., 0., yol
    k = min(range(min(len(yol), 25)), key=lambda n: math.hypot(yol[n][0] - x, yol[n][1] - y)); yol = yol[k:]
    h = next((p for p in yol if math.hypot(p[0] - x, p[1] - y) > .8), yol[-1]); f = (math.atan2(h[1] - y, h[0] - x) - yon + math.pi) % (2 * math.pi) - math.pi
    u = math.hypot(yol[-1][0] - x, yol[-1][1] - y)
    w = max(-.6, min(.6, 1.5 * f)); return (0. if abs(f) > math.radians(25) else min(en_hiz, .3 + .5 * u) * (1 - abs(f) / 1.2)), w, yol


def yol_acik(h, x, y, yon, v, w, t, d=None):
    """Son denetim: önümüzdeki 1,5 saniyede gövde bir engele değecek mi, önümüz görülüyor mu?"""
    d = h.uzaklik(t) if d is None else d
    for k in range(1, 7):
        s = k * .25; a = yon + w * s; gx, gy = x + v * s * math.cos(a), y + v * s * math.sin(a)
        for u in (-.45, 0, .45):
            i, j = h.yer(gx + u * math.cos(a), gy + u * math.sin(a))
            if 0 <= i < N and 0 <= j < N and d[i, j] < .72: return False
    if v > 0:
        i, j = h.yer(x + 1.5 * math.cos(yon), y + 1.5 * math.sin(yon))
        if 0 <= i < N and 0 <= j < N and not np.isfinite(h.alt[max(0, i - 1):i + 2, max(0, j - 1):j + 2]).any(): return False      # görmediği yere girmez
    return True
