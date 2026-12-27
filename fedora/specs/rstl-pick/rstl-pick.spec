Name:           rstl-pick
Version:        2.7.5
Release:        1%{?dist}
Summary:        Compact fuzzy-search TUI app picker for the rstl.sway desktop
License:        MIT
URL:            https://github.com/arozoid/rstl-pick
Source0:        v2.7.5.tar.gz

BuildArch:      noarch

BuildRequires:  coreutils
BuildRequires:  findutils

Requires:       glibc gcc-libs ratl cargo rust

%description
Compact fuzzy-search TUI app picker for the rstl.sway desktop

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
