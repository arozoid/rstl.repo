Name:           disktui
Version:        1.3.0
Release:        1%{?dist}
Summary:        TUI for disk management and partitioning
License:        MIT
URL:            https://github.com/mkbula/disktui
Source0:        v1.3.0.tar.gz

BuildArch:      noarch

BuildRequires:  coreutils
BuildRequires:  findutils

Requires:       gcc-libs parted e2fsprogs cryptsetup polkit which util-linux rustup

%description
TUI for disk management and partitioning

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
