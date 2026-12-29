"""İzinli frekanslar arasından saate göre seçim. Kabaca bir plandır; iyonosonda verisinin yerini tutmaz."""
import math, time


def gunes_yuksekligi(enlem, boylam, t):
    g = time.gmtime(t); gun = g.tm_yday + (g.tm_hour - 12) / 24
    dek = math.radians(-23.44) * math.cos(2 * math.pi * (gun + 10) / 365.25)
    saat = math.radians(15 * (g.tm_hour + g.tm_min / 60 - 12) + boylam); e = math.radians(enlem)
    return math.degrees(math.asin(math.sin(e) * math.sin(dek) + math.cos(e) * math.cos(dek) * math.cos(saat)))


def hedef_khz(enlem, boylam, t):
    """Gece ~3,5 MHz, gün ortasında ~7 MHz: 0-650 km için olağan NVIS çalışma aralığı."""
    y = gunes_yuksekligi(enlem, boylam, t)
    return 3500 + 3500 * min(1, max(0, (y + 12) / 52))


def sirala(frekanslar, enlem, boylam, t):
    h = hedef_khz(enlem, boylam, t)
    return sorted(frekanslar, key=lambda f: abs(math.log(f / h)))
