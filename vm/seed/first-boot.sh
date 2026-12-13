#!/bin/bash
# Called only by ltos-first-boot in the fresh, disposable cloud guest.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive LC_ALL=C.UTF-8 NEEDRESTART_MODE=a
state=/var/lib/ltos
report() {
    printf 'LTOS_%s\n' "$*" | tee /dev/ttyS0 >/dev/tty1
}
trap 'report "ERROR  Setup stopped. Check internet and restart the VM. Log: /var/log/ltos-install.log" || true' ERR
exec >>/var/log/ltos-install.log 2>&1
test "$(systemd-detect-virt)" = qemu
test "$(id -u)" -eq 0
. /etc/os-release
test "$VERSION_ID" = 26.04 && test "$(dpkg --print-architecture)" = amd64 || exit 2
test ! -e "$state/ready" || exit 0
report "START  1/5  LTOS 0.1-lab. Preparing a private test account."
if ! test -f "$state/initialized"; then
    modprobe qemu_fw_cfg
    pw="$(cat /sys/firmware/qemu_fw_cfg/by_name/opt/ltos/password/raw)"
    [[ "$pw" =~ ^[a-z]{18}$ ]] || { report "ERROR  Start a fresh VM with the launcher."; exit 2; }
    printf 'ltos:%s\n' "$pw" | chpasswd
    unset pw
    touch "$state/initialized"
fi
systemctl stop apt-daily.timer apt-daily-upgrade.timer
report "INDEX  2/5  Downloading Ubuntu package indexes. Please wait."
opts=(-o Acquire::Retries=4 -o DPkg::Lock::Timeout=300 -o Acquire::Languages=none)
apt-get "${opts[@]}" -o APT::Update::Error-Mode=any update
report "INSTALL  3/5  Installing GNOME and LTOS. This may take 10-40 minutes."
dpkg --configure -a
apt-get "${opts[@]}" install -y --no-install-recommends --no-remove \
    /opt/ltos/ltos-lab.deb gdm3 gnome-session gnome-shell gnome-control-center \
    gnome-settings-daemon gnome-terminal nautilus gnome-text-editor dbus-user-session \
    xserver-xorg xwayland xdg-desktop-portal-gnome xdg-desktop-portal-gtk xdg-user-dirs \
    epiphany-browser libreoffice-writer libreoffice-l10n-lt libreoffice-gtk3 libgl1-mesa-dri \
    adwaita-icon-theme gnome-keyring pipewire-pulse wireplumber locales language-pack-lt \
    language-pack-gnome-lt tzdata keyboard-configuration libglib2.0-bin xdg-utils fonts-dejavu-core
report "PROFILE  4/5  Setting up the Lithuanian desktop."
locale-gen lt_LT.UTF-8 en_US.UTF-8
update-locale LANG=lt_LT.UTF-8
timedatectl set-timezone Europe/Vilnius
cat >/etc/default/keyboard <<'EOF'
XKBMODEL="pc105"
XKBLAYOUT="lt,us"
XKBVARIANT=","
XKBOPTIONS="grp:win_space_toggle"
BACKSPACE="guess"
EOF
install -m 644 /opt/ltos/gnome.override /usr/share/glib-2.0/schemas/99_ltos.gschema.override
glib-compile-schemas /usr/share/glib-2.0/schemas
install -d -o ltos -g ltos -m 700 /home/ltos/.config /home/ltos/.config/autostart
install -o ltos -g ltos -m 644 /usr/share/applications/lt.ltos.Info.desktop /home/ltos/.config/autostart/lt.ltos.Info.desktop
install -d -m 755 /var/lib/AccountsService/users
printf '[User]\nSession=gnome\nXSession=gnome\nLanguage=lt_LT.UTF-8\nSystemAccount=false\n' > /var/lib/AccountsService/users/ltos
chmod 600 /var/lib/AccountsService/users/ltos
test -f /usr/share/wayland-sessions/gnome.desktop
runuser -u ltos -- test -w /home/ltos/.config
runuser -u ltos -- env LANG=lt_LT.UTF-8 LC_ALL=lt_LT.UTF-8 ltos-info --report
test -z "$(dpkg --audit)"
apt-get check
test "$(dpkg-query -W -f='${Version}' ltos-lab)" = '0.1~lab3'
systemctl daemon-reload
systemctl set-default graphical.target
if ! test -e /etc/systemd/system/display-manager.service; then systemctl enable gdm3; fi
systemctl start apt-daily.timer apt-daily-upgrade.timer
systemctl --no-block start gdm.service
touch "$state/ready"
report "READY  5/5  GNOME is starting. Select LTOS and use the password shown by the launcher."
