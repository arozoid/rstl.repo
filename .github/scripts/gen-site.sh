#!/usr/bin/env bash
# gen-site.sh <site-dir> [repository]
#
# Generate a tiny GitHub Pages site whose only job is to redirect visitors to
# the rstl.repo GitHub Releases page. Package binaries and repository metadata
# live on Releases, not here; this keeps the Pages artifact well below GitHub's
# 1 GB upload limit.
set -euo pipefail

site=${1:?usage: gen-site.sh <site-dir> [repository]}
repo=${2:-${GITHUB_REPOSITORY:-arozoid/rstl.repo}}
target=${RELEASES_URL:-https://github.com/${repo}/releases/latest}

mkdir -p "$site/arch" "$site/fedora" "$site/void"

escaped=$(printf '%s' "$target" \
  | sed -e 's/&/\&amp;/g' -e 's/"/\&quot;/g' -e "s/'/\&apos;/g" \
        -e 's/</\&lt;/g' -e 's/>/\&gt;/g')

write_redirect() {
  local path=$1 label=$2
  cat > "$path" <<EOF
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="refresh" content="0; url=$escaped">
<link rel="canonical" href="$escaped">
<title>$label — rstl.repo</title>
</head>
<body>
<p>Redirecting to <a href="$escaped">rstl.repo releases</a>.</p>
</body>
</html>
EOF
}

write_redirect "$site/index.html"      "rstl.repo"
write_redirect "$site/arch/index.html" "Arch packages"
write_redirect "$site/fedora/index.html" "Fedora packages"
write_redirect "$site/void/index.html" "Void packages"
write_redirect "$site/404.html"        "rstl.repo"

echo "generated redirects to $target"
