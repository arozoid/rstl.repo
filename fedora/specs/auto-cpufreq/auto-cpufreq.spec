Name:           auto-cpufreq
Version:        3.2.0
Release:        1%{?dist}
Summary:        Automatic CPU speed & power optimizer for Linux
License:        LGPL-3.0-only
URL:            https://github.com/AdnanHodzic/auto-cpufreq
Source0:        https://github.com/AdnanHodzic/auto-cpufreq/archive/refs/tags/v%{version}.tar.gz

BuildArch:      noarch
BuildRequires:  python3-devel
BuildRequires:  python3-build
BuildRequires:  python3-installer
BuildRequires:  python3-poetry-core
BuildRequires:  python3-poetry-dynamic-versioning
BuildRequires:  python3-setuptools
BuildRequires:  python3-wheel

Requires:       python3
Requires:       python3-distro
Requires:       python3-psutil
Requires:       python3-requests
Requires:       python3-setuptools
Requires:       systemd

%description
Automatic CPU speed & power optimizer for Linux.

%prep
%autosetup -n auto-cpufreq-%{version}

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files auto_cpufreq

install -Dm644 scripts/auto-cpufreq.service %{buildroot}%{_unitdir}/auto-cpufreq.service
install -Dm644 scripts/org.auto-cpufreq.pkexec.policy %{buildroot}%{_datadir}/polkit-1/actions/org.auto-cpufreq.pkexec.policy
install -Dm644 auto-cpufreq.conf-example %{buildroot}%{_docdir}/%{name}/auto-cpufreq.conf-example
install -Dm644 LICENSE %{buildroot}%{_licensedir}/%{name}/LICENSE

%files -f %{pyproject_files}
%license LICENSE
%doc README.md auto-cpufreq.conf-example
%{_bindir}/auto-cpufreq
%{_bindir}/auto-cpufreq-gtk
%{_unitdir}/auto-cpufreq.service
%{_datadir}/polkit-1/actions/org.auto-cpufreq.pkexec.policy

%changelog
* Sat Dec 19 2026 rstl.repo <rstl@arozoid.dev> - %{version}-1
- Add auto-cpufreq
