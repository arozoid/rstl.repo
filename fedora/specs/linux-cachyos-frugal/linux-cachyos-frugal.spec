Name:           linux-cachyos-frugal
Version:        0.2.0
Release:        1%{?dist}
Summary:        Build and deploy FRUGAL boot artifacts from the latest prebuilt CachyOS kernel
License:        GPL-3.0-or-later
URL:            https://github.com/arozoid/rstl.repo
Source0:        initrd.gz

BuildArch:      noarch

BuildRequires:  coreutils
BuildRequires:  findutils

Requires:       bash coreutils findutils util-linux gzip cpio kmod squashfs-tools zstd curl libarchive

%description
Build and deploy FRUGAL boot artifacts from the latest prebuilt CachyOS kernel

%prep
%setup -q

%build
%configure
make %{?_smp_mflags}

%install
make install DESTDIR=%{buildroot}

mkdir -p %{buildroot}/usr/share/licenses/%{name}
install -m 0644 LICENSE %{buildroot}/usr/share/licenses/%{name}/LICENSE 2>/dev/null || true
install -m 0644 LICENSE* %{buildroot}/usr/share/licenses/%{name}/ 2>/dev/null || true

%changelog
* Mon Oct 19 2026 rstl.repo <rstl@arozoid.dev> - %{version}-1
- Initial Fedora package
