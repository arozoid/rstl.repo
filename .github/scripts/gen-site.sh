#!/usr/bin/env bash
# gen-site.sh <repo-dir> [github-repo] [release-tag]
# Generate a plain HTML site. Package metadata stays functional for package
# managers; package binaries are served from GitHub Releases.
set -euo pipefail

dir=${1:?usage: gen-site.sh <repo-dir> [github-repo] [release-tag]}
repo=${2:-${GITHUB_REPOSITORY:-arozoid/rstl.repo}}
tag=${3:-${RELEASE_TAG:-latest}}
cd "$dir"

release_url="https://github.com/${repo}/releases/latest"
download_base="https://github.com/${repo}/releases/latest/download"

escape() { sed -e 's/&/\&amp;/g' -e 's/</\&lt;/g' -e 's/>/\&gt;/g'; }

cat > index.html <<EOF
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>rstl.repo</title>
</head>
<body>
<h1>rstl.repo</h1>
<p>Package repository for <a href="https://github.com/arozoid/rstl.sway/">rstl.sway</a>. Package files are hosted on <a href="$release_url">GitHub Releases</a>.</p>

<h2>Arch Linux</h2>
<p>Add to <code>/etc/pacman.conf</code>:</p>
<pre>[rstl-repo]
SigLevel = Optional TrustAll
Server = $download_base</pre>

<h2>Fedora</h2>
<p>Save as <code>/etc/yum.repos.d/rstl.repo</code>:</p>
<pre>[rstl-repo]
name=rstl.repo
baseurl=https://arozoid.github.io/rstl.repo/fedora/
enabled=1
gpgcheck=0</pre>
<p>Metadata is on Pages; package downloads point to <a href="$release_url">GitHub Releases</a>.</p>

<h2>Void Linux</h2>
<p>Add to <code>/etc/xbps.d/0-rstl.conf</code>:</p>
<pre>repository=$download_base</pre>
<p>Accept the repository signing key on first sync.</p>

<p><a href="$release_url">Browse packages / downloads</a></p>
</body>
</html>
EOF

cat > 404.html <<EOF
<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>Not found - rstl.repo</title></head>
<body>
<h1>Not found</h1>
<p>Package downloads are on <a href="$release_url">GitHub Releases</a>.</p>
<p><a href="./index.html">Home</a></p>
</body>
</html>
EOF

echo "generated site"
