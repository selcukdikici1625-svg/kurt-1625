"""Yeni robot anahtarı üretir. Anahtarı robota ve alıcıya elden taşıyın; ağdan veya e-postayla yollamayın."""
import argparse, os, secrets, shutil


def main():
    p = argparse.ArgumentParser(description=__doc__); p.add_argument("robot", type=int); p.add_argument("--dizin", default="/etc/kurt1625/anahtar"); a = p.parse_args()
    if not 1 <= a.robot <= 255: p.error("robot no 1-255")
    y = f"{a.dizin}/{a.robot}.key"
    f = os.open(y, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o640)      # var olan anahtarın üstüne yazmaz
    os.write(f, (secrets.token_hex(32) + "\n").encode()); os.close(f)
    if os.geteuid() == 0:
        try: shutil.chown(y, "root", "kurt1625")
        except LookupError: pass
    print(y)


if __name__ == "__main__": main()
