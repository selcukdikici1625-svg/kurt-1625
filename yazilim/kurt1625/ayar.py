"""/etc/kurt1625/*.toml ayarlarını okur ve denetler."""
import tomllib


def oku(yol):
    with open(yol, "rb") as f: return tomllib.load(f)


def frekans_denetle(t):
    """Verici, izin belgesi ve frekanslar girilmeden çalışmaz."""
    if not str(t.get("izin_belgesi", "")).strip():
        raise SystemExit("Verici kapalı: robot.toml [telsiz] izin_belgesi boş. Yetkili kurumdan frekans ve kripto izni alın.")
    f = t.get("frekanslar_khz", [])
    if not f or any(not isinstance(x, (int, float)) or not 1600 <= x <= 30000 for x in f):
        raise SystemExit("Verici kapalı: frekanslar_khz 1600-30000 arasında izinli frekanslar içermeli.")
    if not 0 < t.get("guc_w", 0) <= t.get("en_cok_guc_w", 0):
        raise SystemExit("Verici kapalı: guc_w, izindeki en_cok_guc_w değerini aşamaz.")
    return sorted(f)
