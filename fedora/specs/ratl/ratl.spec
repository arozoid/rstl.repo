Name:           ratl
Version:        1.1.0
Release:        1%{?dist}
Summary:        Declarative .ratml terminal dialogs rendered with ratatui
License:        MIT
URL:            https://github.com/arozoid/ratl
Source0:        ratl-1.1.0.tar.gz

BuildArch:      x86_64

BuildRequires:  cargo rust
Requires:       glibc libstdc++

%description
ratl renders terminal dialogs from .ratml documents with layout, controls,
validation, styling, and actions. It also accepts JSON dialog documents.

%prep
%setup -q -n ratl-1.1.0

%build
cargo build --release --locked

%install
install -Dm755 target/release/ratl %{buildroot}%{_bindir}/ratl
install -Dm644 LICENSE %{buildroot}/usr/share/licenses/%{name}/LICENSE
install -Dm644 README.md %{buildroot}/usr/share/doc/%{name}/README.md
install -Dm644 reference.ratml %{buildroot}/usr/share/doc/%{name}/reference.ratml
install -Dm644 RELEASE_NOTES.md %{buildroot}/usr/share/doc/%{name}/RELEASE_NOTES.md

%files
%{_bindir}/ratl
/usr/share/licenses/%{name}/LICENSE
/usr/share/doc/%{name}/README.md
/usr/share/doc/%{name}/reference.ratml
/usr/share/doc/%{name}/RELEASE_NOTES.md

%changelog
* Fri Dec 25 2026 rstl.repo <rstl@arozoid.dev> - 1.1.0-1
- replace the interactive schema with a static .ratml api reference
- add date dropdowns, code elements, and selectable or static tables
