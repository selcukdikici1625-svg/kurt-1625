#!/bin/sh
# KURT OS: Debian 13 tabanlı kurulum kalıbı. Bir Debian 13 makinede root olarak çalıştırın:
#   apt install live-build && sudo ./olustur.sh robot     (ya da: alici)
set -eu
R=${1:?robot veya alici}; case $R in robot|alici) ;; *) echo "robot veya alici" >&2; exit 1;; esac
B=$(cd "$(dirname "$0")" && pwd); Y=$B/yapi-$R; mkdir -p "$Y"; cd "$Y"; lb clean 2>/dev/null || true
lb config --distribution trixie --architectures amd64 --archive-areas "main non-free-firmware" --debian-installer live --bootappend-live "boot=live components hostname=kurt-$R locales=tr_TR.UTF-8 keyboard-layouts=tr" --iso-volume "KURT1625-$R"
mkdir -p config/packages.chroot config/package-lists config/includes.chroot/etc/sysctl.d config/hooks/normal
"$B/../paket.sh" "$Y/config/packages.chroot"; [ "$R" = robot ] && rm config/packages.chroot/kurt1625-alici_*.deb || rm config/packages.chroot/kurt1625-robot_*.deb
printf 'linux-image-rt-amd64\nsystemd-sysv\nopenssh-server\nnftables\nchrony\nunattended-upgrades\nwatchdog\ncryptsetup\nfirmware-linux-free\nlocales\n' > config/package-lists/kurt.list.chroot
[ "$R" = alici ] && printf 'caddy\n' >> config/package-lists/kurt.list.chroot
cat > config/includes.chroot/etc/nftables.conf <<'N'
#!/usr/sbin/nft -f
flush ruleset
table inet kurt { chain giris { type filter hook input priority 0; policy drop; ct state established,related accept; iif lo accept; meta l4proto { icmp, ipv6-icmp } accept; tcp dport { 22, 80, 443 } accept } }
N
cat > config/hooks/normal/9000-kurt.hook.chroot <<'H'
#!/bin/sh
set -e
systemctl enable nftables chrony
sed -i 's/^#\?PasswordAuthentication.*/PasswordAuthentication no/; s/^#\?PermitRootLogin.*/PermitRootLogin no/' /etc/ssh/sshd_config
H
chmod +x config/hooks/normal/9000-kurt.hook.chroot; lb build; ls -lh ./*.iso
