Name:           rparted
Version:        0.1.1
Release:        1%{?dist}
Summary:        RatL-based terminal partition manager
License:        MIT
URL:            https://github.com/arozoid/rparted
Source0:        rparted-0.1.1.tar.gz

BuildArch:      x86_64

BuildRequires:  cargo rust
Requires:       glibc libstdc++ parted util-linux sudo ratl >= 1.1.0

%description
rparted is a terminal partition manager built with ratl. It queues partition
operations, displays the pending layout, and applies operations after explicit
confirmation.

%prep
%setup -q -n rparted-0.1.1

%build
cargo build --release --locked

%install
install -Dm755 target/release/rparted %{buildroot}%{_bindir}/rparted
install -Dm644 LICENSE %{buildroot}/usr/share/licenses/%{name}/LICENSE
install -Dm644 README.md %{buildroot}/usr/share/doc/%{name}/README.md
install -Dm644 RELEASE_NOTES.md %{buildroot}/usr/share/doc/%{name}/RELEASE_NOTES.md

%files
%{_bindir}/rparted
/usr/share/licenses/%{name}/LICENSE
/usr/share/doc/%{name}/README.md
/usr/share/doc/%{name}/RELEASE_NOTES.md

%changelog
* Fri Dec 25 2026 rstl.repo <rstl@arozoid.dev> - 0.1.1-1
- add queued partition operations, aligned tables, and GPT partition creation
- resolve queued deletion targets by original partition boundaries
