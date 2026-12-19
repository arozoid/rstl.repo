# python-toml — Fedora no longer packages the `toml` module, but
# python-clickgen does `import toml` at runtime. Built once by shard 0 in CI
# (pure python, no arch counterpart needed — Arch ships python-toml).
Name:           python-toml
Version:        0.10.2
Release:        1%{?dist}
Summary:        Python library for the TOML file format
License:        MIT
URL:            https://github.com/uiri/toml
Source0:        https://github.com/uiri/toml/archive/refs/tags/%{version}.tar.gz
BuildArch:      noarch

%global __os_install_post %{nil}
%global debug_package %{nil}

BuildRequires:  coreutils
BuildRequires:  python-build
BuildRequires:  python-installer
BuildRequires:  python-setuptools
BuildRequires:  python-wheel

%description
Toml (Tomas's Obvious Minimal Language) is a format for storing configuration
data. It aims to be an easy to read, very minimal format which maps unambiguously
to a hash and is universally usable as a serialization format.

%prep
%setup -q -n toml-%{version}

%build
python3 -m build --wheel --no-isolation

%install
python3 -m installer --destdir=%{buildroot} dist/*.whl
mkdir -p %{buildroot}/usr/share/licenses/%{name}
install -m 0644 LICENSE %{buildroot}/usr/share/licenses/%{name}/LICENSE

%files
/usr/lib/python3*/site-packages/toml/
/usr/lib/python3*/site-packages/toml-*.dist-info/
/usr/share/licenses/%{name}/LICENSE
