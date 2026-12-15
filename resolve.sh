#!/usr/bin/env bash
# resolve.sh — resolve the latest version for a package's upstream.
#
# Usage: resolve.sh <PKGBUILD>
#
# Reads the package's `url`, `pkgname`, and an `# auto:` marker:
#   # auto: release  -> pkgver = latest upstream release/tag (leading "v" stripped)
#   # auto: date     -> pkgver = YYYYMMDD, and _commit = latest commit sha
#
# Prints one or more `KEY=value` lines to stdout (pkgver and possibly _commit).
set -euo pipefail

pkgbuild=$1

url=$(bash -c '. "$1"; printf "%s" "$url"' bash "$pkgbuild")
pkgname=$(bash -c '. "$1"; printf "%s" "$pkgname"' bash "$pkgbuild")
mode=$(grep -oE '^# auto: (release|date)' "$pkgbuild" | awk '{print $3}')

case "$mode" in
  date)
    # No upstream releases: use today's date for the version, track latest commit.
    sha=$(curl -fsSL -H "User-Agent: rstl-repo" \
      "https://api.github.com/repos/${url#https://github.com/}/commits?per_page=1" \
      | grep -oE '"sha":"[0-9a-f]{40}"' | head -1 | grep -oE '[0-9a-f]{40}')
    printf 'pkgver=%s\n_commit=%s\n' "$(date +%Y%m%d)" "$sha"
    ;;
  release)
    # Use the latest upstream release tag. Prefer the releases API (actual
    # published releases, not stray tags without assets), then fall back to tags.
    case "$url" in
      https://codeberg.org/*)
        json=$(curl -fsSL "https://codeberg.org/api/v1/repos/${url#https://codeberg.org/}/releases?limit=50" 2>/dev/null || true)
        if [ -z "$json" ] || [ "$json" = "[]" ]; then
          json=$(curl -fsSL "https://codeberg.org/api/v1/repos/${url#https://codeberg.org/}/tags?limit=50")
        fi
        ;;
      https://github.com/*)
        json=$(curl -fsSL -H "User-Agent: rstl-repo" \
          "https://api.github.com/repos/${url#https://github.com/}/releases?per_page=50" 2>/dev/null || true)
        if [ -z "$json" ] || [ "$json" = "[]" ]; then
          json=$(curl -fsSL -H "User-Agent: rstl-repo" \
            "https://api.github.com/repos/${url#https://github.com/}/tags?per_page=50")
        fi
        ;;
      *)
        echo "resolve.sh: unsupported host in url: $url" >&2
        exit 1
        ;;
    esac
    # Gather version-like tags, then pick the highest by numeric version sort.
    # Tags may carry a Python-style ".postN" suffix (e.g. 0.10.1.post1).
    # Dotted versions win: some upstreams push bare-numeric git/timestamp
    # tags (e.g. 1410987542 style) which must not outrank real releases
    # like 2.1, so bare numbers are only a last resort.
    dotted=() bare=()
    while IFS= read -r tag; do
      [ -z "$tag" ] && continue
      bare_tag=${tag#v}
      if [[ $bare_tag =~ ^[0-9]+(\.[0-9]+)+(\.post[0-9]+)?$ ]]; then
        dotted+=("$bare_tag")
      elif [[ $bare_tag =~ ^[0-9]+$ ]]; then
        bare+=("$bare_tag")
      fi
    done < <(printf '%s' "$json" | python3 -c '
import json, sys
try:
    data = json.load(sys.stdin)
except Exception:
    raise SystemExit(0)
if isinstance(data, list):
    for item in data:
        if isinstance(item, dict) and item.get("draft") is False and item.get("prerelease") is True:
            continue
        tag = (item.get("tag_name") or item.get("name") or "") if isinstance(item, dict) else ""
        if tag:
            print(tag)
' 2>/dev/null || printf '%s' "$json" | grep -oE '"name":"[^"]*"' | sed -E 's/^"name":"//;s/"$//')
    if [ "${#dotted[@]}" -gt 0 ]; then cands=("${dotted[@]}")
    elif [ "${#bare[@]}" -gt 0 ]; then cands=("${bare[@]}")
    else
      echo "resolve.sh: no version-like tag found for $url" >&2
      exit 1
    fi
    best=$(printf '%s\n' "${cands[@]}" | {
      while IFS= read -r ver; do
        base=${ver%%.post*}
        post=0
        [[ $ver != "$base" ]] && post=${ver##*.post}
        IFS=. read -r a b c <<<"$base"
        printf '%03d.%03d.%03d.%03d %s\n' "${a:-0}" "${b:-0}" "${c:-0}" "$post" "$ver"
      done
    } | sort -r | head -1 | awk '{print $2}')
    printf 'pkgver=%s\n' "$best"
    ;;
  *)
    echo "resolve.sh: $pkgbuild has no '# auto:' marker" >&2
    exit 1
    ;;
esac
