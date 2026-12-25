Name:           ratl
Version:        0.6.2
Release:        1%{?dist}
Summary:        JSON-driven terminal dialogs rendered with ratatui
License:        MIT
URL:            https://github.com/arozoid/ratl
Source0:        v0.6.1.tar.gz

BuildArch:      x86_64

BuildRequires:  cargo rust

Requires:       glibc libstdc++

%description
ratl is a declarative terminal-dialog tool in the spirit of zenity, yad, and
gtkdialog. Dialogs are described in JSON and rendered with ratatui, making it
useful for shell scripts and installer frontends that should not depend on a
graphical toolkit.

%prep
%setup -q

%build
cargo build --release --locked

%install
install -Dm755 target/release/ratl %{buildroot}%{_bindir}/ratl
install -Dm644 LICENSE %{buildroot}/usr/share/licenses/%{name}/LICENSE
install -Dm644 README.md %{buildroot}/usr/share/doc/%{name}/README.md
install -Dm644 schema.json %{buildroot}/usr/share/doc/%{name}/schema.json

%files
%{_bindir}/ratl
/usr/share/licenses/%{name}/LICENSE
/usr/share/doc/%{name}/README.md
/usr/share/doc/%{name}/schema.json

%changelog
* Fri Dec 25 2026 rstl.repo <rstl@arozoid.dev> - 0.6.2-1
- Add shape/bar/line graph elements, button reset/focus actions, and dropdown menus

* Sun Dec 20 2026 rstl.repo <rstl@arozoid.dev> - 0.6.1-1
- Ship theme presets, flex layout primitives, wheel-scrolling selects and
  click-accurate sliders from ratl 0.6.x

* Mon Dec 14 2026 rstl.repo <rstl@arozoid.dev> - 0.5.0-1
- Ship the cleaned-up choice navigation and large-slider implementation

* Tue Nov 03 2026 rstl.repo <rstl@arozoid.dev> - 0.4.0-1
- Support full-range sliders and focus navigation across choice controls

* Tue Nov 03 2026 rstl.repo <rstl@arozoid.dev> - 0.3.0-1
- Add fullscreen dialogs, fixed box widths, slider numeric entry, and searchable boxes

* Thu Oct 22 2026 rstl.repo <rstl@arozoid.dev> - %{version}-1
- Initial Fedora package
