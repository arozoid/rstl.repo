# rstl.repo

custom pacman repository for the [rstl.sway](https://github.com/arozoid/rstl.sway/) rice

## packages

- `rstlpk`: Minimal polkit authentication agent (no gtk)
- `dssd`: Dead simple freedesktop SecretService implementation
- `xdg-desktop-portal-termfilechooser`: Terminal file chooser portal backend
- `yambar`: Modular status panel (built without -Werror)
- `ttf-jetbrains-mono-nerd-min`: JetBrains Mono Nerd Font — regular weight only (replaces `ttf-jetbrains-mono-nerd`)
- `papirus-icon-theme-dark-only`: Papirus-Dark icon theme only (replaces `papirus-icon-theme`)
- `adwaita-icon-theme-dark`: GNOME standard Adwaita icons (dark-capable) without the `adwaita-cursors` dependency
- `xcursor-pro-dark`: Modern Professional Dark cursor theme only (replaces `xcursor-pro-cursor-theme`)
- `notwaita-cursors-grey`: Grey Notwaita cursor theme — Adwaita-inspired, HiDPI (grey only)
- `python-clickgen`: X11 & Windows cursor building API (build dep of `xcursor-pro-dark`)
- `python-yewtube-search-python`: Search for YouTube videos/channels/playlists without the Data API (runtime dep of `yewtube`)

- `bluetuith`: TUI-based bluetooth connection manager
- `clipse`: Configurable TUI clipboard manager for Unix
- `disktui`: TUI for disk management and partitioning
- `latuicon`: TUI icon picker (emojis / kaomojis / unicode / nerd fonts)
- `linux-cachyos-frugal`: Build and deploy FRUGAL boot artifacts from the latest prebuilt CachyOS kernel
- `rstl-pick`: Compact fuzzy search TUI picker for terminal apps (nmtui / wiremix / clipse / bluetuith / latuicon)
- `xeo`: The `.xeo` scripting language interpreter (edition 2024)
- `xeon`: The 'modern' package manager for `.xeo` packages
- `calawk`: Small interactive expression calculator wrapper around awk
- `oxicord`: Vim-native Discord TUI client
- `concord`: Feature-rich TUI client for Discord (built from source; voice calls & screen share included)
- `rovr`: Post-modern terminal file explorer (Nuitka binary)
- `yewtube`: Terminal-based YouTube player and downloader
- `myx`: Lean, beautiful terminal Spotify player
- `chroncal`: Terminal-first calendar, todo and journal manager
- `fzf-tab`: Replace zsh's default completion selection menu with fzf
- `zsh-auto-notify`: Automatic notification when a long-running command finishes
- `vectorcraft`: Vector illustration; an open-source, clean-room reimplementation of Adobe Illustrator, rebuilt in pure Rust
- `filmcraft`: Video editing, color and sound; an open-source, clean-room reimplementation of Adobe Premiere Pro, rebuilt in pure Rust
- `photocraft`: Image editing; an open-source, clean-room reimplementation of Adobe Photoshop, rebuilt in pure Rust
- `pdfcraft`: The PDF workbench; an open-source, clean-room reimplementation of Adobe Acrobat, rebuilt in pure Rust
- `lightcraft`: Photo library and raw development; an open-source, clean-room reimplementation of Adobe Lightroom, rebuilt in pure Rust
- `designcraft`: Page layout and publishing; an open-source, clean-room reimplementation of Adobe InDesign, rebuilt in pure Rust
- `effectcraft`: Motion graphics and visual effects; an open-source, clean-room reimplementation of Adobe After Effects, rebuilt in pure Rust
- `wordcraft`: Writing and document design; an open-source, clean-room reimplementation of Microsoft Word, rebuilt in pure Rust
- `gridcraft`: Spreadsheets and data; an open-source, clean-room reimplementation of Microsoft Excel, rebuilt in pure Rust
- `deckcraft`: Presentations and slide shows; an open-source, clean-room reimplementation of Microsoft PowerPoint, rebuilt in pure Rust
- `figcraft`: Interface design; an open-source, clean-room reimplementation of Figma, rebuilt in pure Rust
- `soundcraft`: Recording, editing and mixing audio; an open-source, clean-room reimplementation of Avid Pro Tools, rebuilt in pure Rust
- `cadcraft`: Computer-aided design and drafting; an open-source, clean-room reimplementation of Autodesk AutoCAD, rebuilt in pure Rust

Packages auto-track their upstream: repos with releases use the latest release tag as the version (e.g. `3.5.1`); repos without releases use `YYYYMMDD`. `resolve.sh` + `inject.sh` patch the PKGBUILD at build time, so a scheduled build picks up new upstream versions automatically — no manual bumps needed. A few packages are pinned instead (no `# auto:` marker) because an auto-track version cannot resolve correctly, e.g. `calawk` and `python-yewtube-search-python`.

## usage

download the `.pkg.tar.zst` file you want from the [latest release](https://github.com/arozoid/rstl.repo/releases/latest), then install it directly:

```bash
sudo pacman -U ./<package>-<version>-1-x86_64.pkg.tar.zst
```

the GitHub Pages site redirects to the releases page; it no longer hosts a pacman repository. older snapshots remain available from the previous releases.

## adding a new package

1. create a directory in `pkgbuilds/<pkgname>/`
2. add a `PKGBUILD` file
3. add an `# auto:` marker to tell the build how to version it:
   - `# auto: release` — package version = upstream's latest release tag (leading `v` stripped)
   - `# auto: date` — package version = `YYYYMMDD`; add `_commit=""` and set
     `source=(... ::$url/archive/$_commit.tar.gz)` with `build/package` cd'ing into
     `$srcdir/$pkgname-$_commit`
4. push to `main` — the workflow will build it automatically

## building locally

```bash
chmod +x build.sh
./build.sh
```

---

the main goal of this was mostly to experiment with pacman repos, and also make rstl.sway installation easier and faster
