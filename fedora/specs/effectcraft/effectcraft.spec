Name:           effectcraft
Version:        0.9.2
Release:        1%{?dist}
Summary:        Motion graphics and visual effects; an open-source, clean-room reimplementation of Adobe After Effects, rebuilt in pure Rust
License:        Apache-2.0 and MIT
URL:            https://github.com/storytold/effectcraft
Source0:        effectcraft-0.9.2-linux-x86_64.AppImage
Source1:        LICENSE-APACHE
Source2:        LICENSE-MIT

BuildArch:      noarch

BuildRequires:  coreutils
BuildRequires:  findutils
BuildRequires:  python3

Requires:       dbus glibc libgcc libglvnd libX11 libxcb libXcursor libXi libxkbcommon libxkbcommon-x11 vulkan-loader wayland fuse fuse-libs

%description
Motion graphics and visual effects; an open-source, clean-room reimplementation of Adobe After Effects, rebuilt in pure Rust

%prep
%setup -q -c -n %{name}-%{version}

%build
# Prebuilt AppImage binary, nothing to compile

%install
mkdir -p %{buildroot}/usr/bin
mkdir -p %{buildroot}/usr/share/applications
mkdir -p %{buildroot}/usr/share/icons/hicolor
mkdir -p %{buildroot}/usr/share/metainfo
mkdir -p %{buildroot}/usr/share/mime/packages
mkdir -p %{buildroot}/usr/share/licenses/%{name}

install -m 0755 %{SOURCE0} %{buildroot}/usr/bin/%{name}

# extract only desktop integration metadata (app is shipped as the AppImage itself)
chmod +x %{SOURCE0}
./%{SOURCE0} --appimage-extract usr/share >/dev/null 2>&1 || true
if [ -d squashfs-root/usr/share/applications ]; then
    find squashfs-root/usr/share/applications -maxdepth 1 -type f -name '*.desktop' -exec sh -c 'for f do install -m 0644 "$f" "%{buildroot}/usr/share/applications/$(basename "$f")"; sed -i "s|^Exec=.*|Exec=/usr/bin/%{name}|" "%{buildroot}/usr/share/applications/$(basename "$f")"; done' sh {} +
fi
if ! find %{buildroot}/usr/share/applications -maxdepth 1 -type f -name '*.desktop' -print -quit | grep -q .; then
    python3 - '%{name}' '%{summary}' '%{buildroot}/usr/share/applications/%{name}.desktop' squashfs-root/usr/share/metainfo squashfs-root/usr/share/icons <<'PYDESKTOP'
import glob, os, sys, xml.etree.ElementTree as ET
pkg, desc, output, metainfo, icons = sys.argv[1:]
name, summary, icon = pkg, desc, pkg
for path in glob.glob(os.path.join(metainfo, '*.metainfo.xml')) + glob.glob(os.path.join(metainfo, '*.appdata.xml')):
    try:
        root = ET.parse(path).getroot()
        def value(tag):
            e = root.find('.//' + tag)
            return (e.text or '').strip() if e is not None else ''
        name, summary, icon = value('name') or name, value('summary') or summary, value('icon') or icon
        break
    except (ET.ParseError, OSError):
        continue
for path in glob.glob(os.path.join(icons, '**', icon + '.*'), recursive=True):
    icon = os.path.splitext(os.path.basename(path))[0]
    break
with open(output, 'w') as f:
    f.write('[Desktop Entry]\nType=Application\nName=' + name.replace('\n', ' ') + '\nComment=' + summary.replace('\n', ' ') + '\nExec=/usr/bin/' + pkg + '\nIcon=' + icon + '\nTerminal=false\nCategories=Graphics;\n')
PYDESKTOP
fi
if [ -d squashfs-root/usr/share/icons ]; then
    cp -a squashfs-root/usr/share/icons %{buildroot}/usr/share/
fi
if [ -d squashfs-root/usr/share/metainfo ]; then
    install -m 0644 squashfs-root/usr/share/metainfo/* %{buildroot}/usr/share/metainfo/
fi
if [ -d squashfs-root/usr/share/mime/packages ]; then
    install -m 0644 squashfs-root/usr/share/mime/packages/* %{buildroot}/usr/share/mime/packages/
fi

# Install licenses
install -m 0644 %{SOURCE1} %{buildroot}/usr/share/licenses/%{name}/LICENSE-APACHE
install -m 0644 %{SOURCE2} %{buildroot}/usr/share/licenses/%{name}/LICENSE-MIT

%changelog
* Mon Oct 19 2026 rstl.repo <rstl@arozoid.dev> - %{version}-1
- Initial Fedora package
