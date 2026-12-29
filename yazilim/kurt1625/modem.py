"""HF (kısa dalga) için dayanıklı 16 tonlu MFSK modem.

31,25 Bd, 500 Hz bant, K=7 1/2 evrişimli kod, yumuşak kararlı Viterbi, tüm çerçeveye yayılan serpiştirme.
Çok yollu yayılım ve sönümlenmeye karşı 32 ms'lik uzun semboller kullanır. Çerçeve 18 saniye sürer.
"""
import numpy as np

FS, N, M = 8000, 256, 16
TON0 = 40                                     # 1250 Hz; bant 1250-1719 Hz
BIT = 128 * 8
KOD = 2 * (BIT + 6)
VERI = KOD // 4                               # 515 veri sembolü
ESLEME = np.array([3, 11, 6, 14, 0, 9, 4, 13, 1, 15, 7, 10, 2, 12, 5, 8])
_S = len(ESLEME)
TOPLAM = VERI + 3 * _S
_yer = np.r_[0:_S, TOPLAM // 2 - _S // 2:TOPLAM // 2 + _S // 2, TOPLAM - _S:TOPLAM]
_veri = np.setdiff1d(np.arange(TOPLAM), _yer)
_gray = np.array([i ^ (i >> 1) for i in range(M)])        # ton -> bit deseni
_ters = np.argsort(_gray)
_bitler = (_gray[:, None] >> np.arange(3, -1, -1)) & 1
_karis = np.random.Generator(np.random.PCG64(1625)).permutation(KOD)
ORNEK = TOPLAM * N

_P = (0o171, 0o133)
_dur = np.arange(64)
_cik = np.array([[[bin(((g << 6) | s) & p).count("1") & 1 for p in _P] for g in (0, 1)] for s in _dur])
_onceki = np.array([[((d << 1) & 63) | k for k in (0, 1)] for d in _dur])      # d = (g<<5)|(s>>1)
_isaret = 1 - 2 * _cik[_onceki, (_dur >> 5)[:, None]]


def kodla(bayt):
    b = np.r_[np.unpackbits(np.frombuffer(bayt, "u1")), np.zeros(6, int)]
    s, c = 0, np.empty(KOD, int)
    for i, g in enumerate(b):
        c[2 * i:2 * i + 2] = _cik[s, g]
        s = (int(g) << 5) | (s >> 1)
    return c


def viterbi(y):
    """y>0 -> bit 0 daha olası."""
    m = np.full(64, -1e9); m[0] = 0
    iz = np.empty((KOD // 2, 64), "u1")
    for t in range(KOD // 2):
        a = m[_onceki] + _isaret[..., 0] * y[2 * t] + _isaret[..., 1] * y[2 * t + 1]
        k = a[:, 1] > a[:, 0]
        iz[t] = k; m = np.where(k, a[:, 1], a[:, 0])
    d, o = 0, np.empty(KOD // 2, "u1")
    for t in range(KOD // 2 - 1, -1, -1):
        o[t] = d >> 5; d = _onceki[d, iz[t, d]]
    return np.packbits(o[:BIT]).tobytes()


def tonla(cerceve):
    """128 bayt -> kayan noktalı ses, tepe 1,0."""
    if len(cerceve) != 128: raise ValueError("çerçeve 128 bayt olmalı")
    c = kodla(cerceve)[_karis].reshape(-1, 4)
    ton = np.empty(TOPLAM, int); ton[_yer] = np.tile(ESLEME, 3); ton[_veri] = _ters[c @ [8, 4, 2, 1]]
    f = np.repeat((ton + TON0) * FS / N, N)
    x = np.sin(2 * np.pi * np.cumsum(f) / FS)             # sürekli faz: komşu kanala taşmayı azaltır
    r = np.sin(np.linspace(0, np.pi / 2, 80)) ** 2
    x[:80] *= r; x[-80:] *= r[::-1]
    return x


class Alici:
    """Ses akışını dinler, bulduğu her aday çerçeveyi (128 bayt, kalite dB, kayma Hz) döndürür."""
    ADIM = N // 4
    KAY = 12                                              # +-12 yarım kutu = +-187 Hz ayar hatası

    def __init__(s): s.t = np.zeros(0); s.atilan = 0

    def _spek(s, x):
        w = np.lib.stride_tricks.sliding_window_view(x, N)[::s.ADIM]
        k = np.arange(2 * TON0 - s.KAY, 2 * (TON0 + M) + s.KAY)
        return np.abs(w @ np.exp(-1j * np.pi * np.outer(np.arange(N), k) / N)) ** 2

    def ekle(s, x):
        s.t = np.r_[s.t, x]
        cik, blok = [], ORNEK // 2
        while len(s.t) >= ORNEK + blok + N:
            c, atla = s._ara(s.t[:ORNEK + blok + N], blok)
            if c: cik.append(c)
            s.t = s.t[atla:]
        return cik

    def bitir(s):
        """Akış sonunda kalan sesi de işler."""
        return s.ekle(np.zeros(ORNEK + ORNEK // 2 + 2 * N))

    def _ara(s, x, blok):
        P = s._spek(x)
        # tepe payı, gürültüsüz seste bile doğru kutuyu komşusundan ayırır
        gur = np.median(P, axis=1, keepdims=True) + P.max(1, keepdims=True) / 30 + 1e-12
        Q = P / gur
        nb, dortte = blok // s.ADIM, N // s.ADIM
        yy = np.arange(nb)[:, None] + _yer * dortte
        en = (0, 0, 0)
        for k in range(2 * s.KAY):
            p = Q[yy, k + 2 * np.tile(ESLEME, 3)].sum(1); i = int(p.argmax())
            if p[i] > en[0]: en = (p[i], i, k)
        puan, i, k = en
        if puan < 3 * _S * 3.4: return None, blok
        bas = i * s.ADIM
        E = P[(i + np.arange(TOPLAM) * dortte)][:, k + 2 * np.arange(M)]
        E = E[_veri]
        yerel = np.sort(E, axis=1)[:, :12].mean(1)
        yerel = np.convolve(np.pad(yerel, 8, mode="edge"), np.ones(17) / 17, "valid") + 1e-12
        L = E / (yerel[:, None] + E.max(1, keepdims=True) / 40)
        lo = np.logaddexp.reduce(np.where(_bitler.T[None] == 0, L[:, None, :], -1e3), axis=2)
        hi = np.logaddexp.reduce(np.where(_bitler.T[None] == 1, L[:, None, :], -1e3), axis=2)
        y = np.empty(KOD); y[_karis] = np.clip(lo - hi, -12, 12).ravel()
        snr = 10 * np.log10(max(E.max(1).mean() / yerel.mean() - 1, 1e-3) * FS / N / 3000)
        return (viterbi(y), round(float(snr), 1), (k - s.KAY) * FS / N / 2), bas + ORNEK - 2 * N
