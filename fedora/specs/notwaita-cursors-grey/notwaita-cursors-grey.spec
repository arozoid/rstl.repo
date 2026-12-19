Name:           notwaita-cursors-grey
Version:        1.0.0.alpha1
Release:        2%{?dist}
Summary:        Grey Notwaita cursor theme - Adwaita-inspired, HiDPI (grey only, trimmed to 24/32/48px)
License:        custom
URL:            https://github.com/ful1e5/notwaita-cursor
Source0:        Notwaita-Gray.tar.xz

BuildArch:      noarch

BuildRequires:  coreutils
BuildRequires:  findutils
BuildRequires:  python3

Requires:       hicolor-icon-theme python

%description
Grey Notwaita cursor theme - Adwaita-inspired, HiDPI (grey only, trimmed to 24/32/48px)

%prep
%setup -q

%build
# Nothing to build

%install
mkdir -p %{buildroot}/usr/share/icons
mkdir -p %{buildroot}/usr/share/licenses/%{name}

cp -a Notwaita-Gray %{buildroot}/usr/share/icons/ 2>/dev/null || cp -a * %{buildroot}/usr/share/icons/ 2>/dev/null || true

# Keep the same cursor sizes as the Arch package (24, 32, and 48 px).
BUILDROOT='%{buildroot}' python3 - <<'PY'
import glob, os, struct

root = os.environ['BUILDROOT'] + '/usr/share/icons'
for path in glob.glob(root + '/**/cursors/*', recursive=True):
    try:
        data = open(path, 'rb').read()
        if data[:4] != b'Xcur':
            continue
        _, header_size, version, count = struct.unpack('<4sIII', data[:16])
        toc = [struct.unpack('<III', data[16 + 12*i:28 + 12*i]) for i in range(count)]
        chunks = []
        for i, (kind, subtype, offset) in enumerate(toc):
            end = toc[i + 1][2] if i + 1 < count else len(data)
            chunk = data[offset:end]
            if kind == 0xfffd0002 and struct.unpack('<3I', chunk[:12])[2] not in {24, 32, 48}:
                continue
            chunks.append((kind, subtype, chunk))
        header = 16 + 12 * len(chunks)
        positions, cursor = [], (header + 7) & ~7
        for kind, subtype, chunk in chunks:
            positions.append((kind, subtype, cursor))
            cursor += len(chunk)
        out = bytearray(b'Xcur' + struct.pack('<III', header_size, version, len(chunks)))
        for item in positions:
            out += struct.pack('<III', *item)
        out += b'\0' * (((header + 7) & ~7) - len(out))
        for (_, _, chunk), (_, _, pos) in zip(chunks, positions):
            out += b'\0' * (pos - len(out))
            out += chunk
        open(path, 'wb').write(out)
    except (OSError, struct.error, IndexError):
        continue
PY

find . -maxdepth 3 -type f -iname 'LICENSE*' -exec install -m 0644 {} %{buildroot}/usr/share/licenses/%{name}/ \;

%changelog
* Mon Oct 19 2026 rstl.repo <rstl@arozoid.dev> - %{version}-1
- Initial Fedora package
