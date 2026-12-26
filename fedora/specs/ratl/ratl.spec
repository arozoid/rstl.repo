Name:           ratl
Version:        1.2.0
Release:        1%{?dist}
Summary:        declarative .ratml terminal dialogs rendered with ratatui
License:        MIT
URL:            https://github.com/arozoid/ratl
Source0:        v1.2.0.tar.gz

BuildArch:      noarch

BuildRequires:  coreutils
BuildRequires:  findutils

Requires:       glibc gcc-libs rust

%description
declarative .ratml terminal dialogs rendered with ratatui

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
