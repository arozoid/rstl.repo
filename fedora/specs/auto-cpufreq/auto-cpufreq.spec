Name:           auto-cpufreq
Version:        3.2.0
Release:        1%{?dist}
Summary:        Automatic CPU speed & power optimizer for Linux
License:        LGPL-3.0-only
URL:            https://github.com/AdnanHodzic/auto-cpufreq
Source0:        v3.2.0.tar.gz

BuildArch:      noarch

BuildRequires:  coreutils
BuildRequires:  findutils

Requires:       python python-distro python-psutil python-requests python-setuptools python-build python-installer python-wheel python-poetry-core python-poetry-dynamic-versioning

%description
Automatic CPU speed & power optimizer for Linux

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
