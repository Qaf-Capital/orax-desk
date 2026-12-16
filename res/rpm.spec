Name:       oraxdesk
Version:    1.5.5
Release:    0
Summary:    RPM package
License:    GPL-3.0
URL:        https://rustdesk.com
Vendor:     rustdesk <info@rustdesk.com>
Requires:   gtk3 libxcb libXfixes alsa-lib libva2 gstreamer1-plugins-base
Recommends: libayatana-appindicator-gtk3 libxdo

# https://docs.fedoraproject.org/en-US/packaging-guidelines/Scriptlets/

%description
The best open-source remote desktop client software, written in Rust.

%prep
# we have no source, so nothing here

%build
# we have no source, so nothing here

%global __python %{__python3}

%install
mkdir -p %{buildroot}/usr/bin/
mkdir -p %{buildroot}/usr/share/oraxdesk/
mkdir -p %{buildroot}/usr/share/oraxdesk/files/
mkdir -p %{buildroot}/usr/share/icons/hicolor/256x256/apps/
mkdir -p %{buildroot}/usr/share/icons/hicolor/scalable/apps/
install -m 755 $HBB/target/release/rustdesk %{buildroot}/usr/bin/oraxdesk
install $HBB/libsciter-gtk.so %{buildroot}/usr/share/oraxdesk/libsciter-gtk.so
install $HBB/res/oraxdesk.service %{buildroot}/usr/share/oraxdesk/files/
install $HBB/res/128x128@2x.png %{buildroot}/usr/share/icons/hicolor/256x256/apps/oraxdesk.png
install $HBB/res/scalable.svg %{buildroot}/usr/share/icons/hicolor/scalable/apps/oraxdesk.svg
install $HBB/res/oraxdesk.desktop %{buildroot}/usr/share/oraxdesk/files/
install $HBB/res/oraxdesk-link.desktop %{buildroot}/usr/share/oraxdesk/files/

%files
/usr/bin/oraxdesk
/usr/share/oraxdesk/libsciter-gtk.so
/usr/share/oraxdesk/files/oraxdesk.service
/usr/share/icons/hicolor/256x256/apps/oraxdesk.png
/usr/share/icons/hicolor/scalable/apps/oraxdesk.svg
/usr/share/oraxdesk/files/oraxdesk.desktop
/usr/share/oraxdesk/files/oraxdesk-link.desktop
/usr/share/oraxdesk/files/__pycache__/*

%changelog
# let's skip this for now

%pre
# can do something for centos7
case "$1" in
  1)
    # for install
  ;;
  2)
    # for upgrade
    systemctl stop oraxdesk || true
  ;;
esac

%post
cp /usr/share/oraxdesk/files/oraxdesk.service /etc/systemd/system/oraxdesk.service
cp /usr/share/oraxdesk/files/oraxdesk.desktop /usr/share/applications/
cp /usr/share/oraxdesk/files/oraxdesk-link.desktop /usr/share/applications/
systemctl daemon-reload
systemctl enable oraxdesk
systemctl start oraxdesk
update-desktop-database

%preun
case "$1" in
  0)
    # for uninstall
    systemctl stop oraxdesk || true
    systemctl disable oraxdesk || true
    rm /etc/systemd/system/oraxdesk.service || true
  ;;
  1)
    # for upgrade
  ;;
esac

%postun
case "$1" in
  0)
    # for uninstall
    rm /usr/share/applications/oraxdesk.desktop || true
    rm /usr/share/applications/oraxdesk-link.desktop || true
    update-desktop-database
  ;;
  1)
    # for upgrade
  ;;
esac
