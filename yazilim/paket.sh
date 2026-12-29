#!/bin/sh
# Üç .deb paketini üretir. Yalnız dpkg-deb gerekir.
set -eu
cd "$(dirname "$0")"; S=$(sed -n 's/^SURUM = "\(.*\)"/\1/p' kurt1625/__init__.py); C=${1:-dist}; mkdir -p "$C"; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; chmod 755 "$T"
yap() { # ad bağımlılık açıklama uzun
  d="$T/$1/DEBIAN"; mkdir -p "$d"
  printf 'Package: %s\nVersion: %s\nSection: science\nPriority: optional\nArchitecture: all\nMaintainer: Selcuk Dikici <274629966+selcukdikici1625-svg@users.noreply.github.com>\nDepends: %s\nInstalled-Size: %s\nHomepage: https://github.com/selcukdikici1625-svg/kurt-1625\nDescription: %s\n %s\n' "$1" "$S" "$2" "$(du -sk "$T/$1" | cut -f1)" "$3" "$4" > "$d/control"
  mkdir -p "$T/$1/usr/share/doc/$1"; cp ../LICENSE "$T/$1/usr/share/doc/$1/copyright"
  [ -d "$T/$1/etc" ] && (cd "$T/$1" && find etc -type f | sed 's|^|/|') > "$d/conffiles"
  find "$T/$1" -type d -exec chmod 755 {} +; find "$T/$1" -type f -exec chmod 644 {} +
  [ -d "$T/$1/usr/bin" ] && chmod 755 "$T/$1"/usr/bin/*; for f in postinst prerm postrm; do [ -f "$d/$f" ] && chmod 755 "$d/$f"; done
  dpkg-deb --root-owner-group --build "$T/$1" "$C/$1_${S}_all.deb" >/dev/null; echo "$C/$1_${S}_all.deb"; }
hizmet() { # paket hizmetler
  mkdir -p "$T/$1/DEBIAN"
  printf '#!/bin/sh\nset -e\nif [ "$1" = configure ] && [ -d /run/systemd/system ]; then systemctl daemon-reload; for h in %s; do systemctl try-restart $h || true; done; fi\n' "$2" > "$T/$1/DEBIAN/postinst"
  printf '#!/bin/sh\nset -e\nif [ "$1" = remove ] && [ -d /run/systemd/system ]; then for h in %s; do systemctl disable --now $h || true; done; fi\n' "$2" > "$T/$1/DEBIAN/prerm"; }
o="$T/kurt1625-ortak"; mkdir -p "$o/usr/lib/python3/dist-packages/kurt1625/statik" "$o/usr/bin" "$o/DEBIAN"
cp kurt1625/*.py "$o/usr/lib/python3/dist-packages/kurt1625/"; rm "$o/usr/lib/python3/dist-packages/kurt1625/kanal.py"; cp kurt1625/statik/* "$o/usr/lib/python3/dist-packages/kurt1625/statik/"; cp paket/bin/kurt-anahtar "$o/usr/bin/"
cat > "$o/DEBIAN/postinst" <<'P'
#!/bin/sh
set -e
if [ "$1" = configure ]; then
  getent passwd kurt1625 >/dev/null || adduser --system --group --home /var/lib/kurt1625 --no-create-home kurt1625
  install -d -o root -g kurt1625 -m 750 /etc/kurt1625 /etc/kurt1625/anahtar
  py3compile -p kurt1625-ortak || true
fi
P
printf '#!/bin/sh\nset -e\npy3clean -p kurt1625-ortak || true\n' > "$o/DEBIAN/prerm"
yap kurt1625-ortak "python3 (>= 3.11), python3-numpy, python3-cryptography, adduser" "KURT 1625 ortak kitapligi" "Sifreli olcum ve komut cercevesi, HF modem ve anahtar araci."
r="$T/kurt1625-robot"; mkdir -p "$r/etc/kurt1625" "$r/usr/bin" "$r/usr/lib/systemd/system"; cp paket/etc/robot.toml "$r/etc/kurt1625/"; cp paket/bin/kurt-robot paket/bin/kurt-konum paket/bin/kurt-gama paket/bin/kurt-surus "$r/usr/bin/"; cp paket/systemd/kurt-robot.service paket/systemd/kurt-konum.service paket/systemd/kurt-gama@.service paket/systemd/kurt-surus.service "$r/usr/lib/systemd/system/"
hizmet kurt1625-robot "kurt-robot kurt-konum kurt-surus"; yap kurt1625-robot "kurt1625-ortak (= $S), gpsd, alsa-utils, libhamlib-utils, python3-scipy, can-utils" "KURT 1625 robot yazilimi" "Olcumleri toplar, sifreler ve HF telsizle yollar. Hizmetler elle etkinlestirilir."
a="$T/kurt1625-alici"; mkdir -p "$a/etc/kurt1625" "$a/usr/bin" "$a/usr/lib/systemd/system"; cp paket/etc/alici.toml "$a/etc/kurt1625/"; cp paket/bin/kurt-alici paket/bin/kurt-kumanda "$a/usr/bin/"; cp paket/systemd/kurt-alici.service "$a/usr/lib/systemd/system/"
hizmet kurt1625-alici kurt-alici; yap kurt1625-alici "kurt1625-ortak (= $S), alsa-utils" "KURT 1625 alici istasyonu" "HF sesini cozer, sifreyi acar, arazi haritasini yayimlar."
