"""Watterson HF kanal benzetimi (ITU-R F.520 / F.1487 deney koşulları). Yalnız test için."""
import numpy as np
from .modem import FS
KOSUL = {"sakin": (.0005, .1), "orta": (.001, .5), "kotu": (.002, 1.0)}      # gecikme farkı (s), frekans yayılması (Hz)


def _sonum(n, yay, r):
    """Gauss Doppler tayflı, birim güçlü karmaşık sönüm."""
    f = np.fft.fftfreq(n, 1 / FS); s = yay / 2
    g = np.fft.ifft((r.normal(size=n) + 1j * r.normal(size=n)) * np.exp(-f**2 / (4 * s * s)))
    return g


def gecir(x, snr_db, kosul=None, kayma=0., tohum=0):
    """snr_db: 3 kHz gürültü bandında ortalama sinyal/gürültü oranı."""
    from scipy.signal import hilbert
    r = np.random.default_rng(tohum); a = hilbert(x); guc = np.mean(np.abs(a) ** 2)
    if kosul:
        d, yay = KOSUL[kosul]; k = round(d * FS); n = len(a); m = max(n, 60 * FS)
        # topluluk ortalamasına göre normalle: tek çerçevedeki derin sönümler korunur
        norm = np.sqrt(np.sum(np.exp(-np.fft.fftfreq(m, 1 / FS)**2 / (yay * yay)**1 / .5)) * 2 / m**2)
        g1, g2 = (_sonum(m, yay, r)[:n] / norm for _ in range(2))
        a = (g1 * a + g2 * np.r_[np.zeros(k), a[:n - k]]) / np.sqrt(2)
    a = a * np.exp(2j * np.pi * kayma * np.arange(len(a)) / FS)
    s = np.sqrt(guc / 2 / 10 ** (snr_db / 10) * (FS / 2) / 3000)
    return a.real + r.normal(size=len(a)) * s
