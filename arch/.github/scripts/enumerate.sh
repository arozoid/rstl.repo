#!/usr/bin/env bash
# enumerate.sh — compute the topological build order of rstl.repo packages and
# shard them across a fixed number of parallel slots.
#
# Prints three lines to stdout:
#   packages_json=<array of {pkg,deps}>  (deps = in-repo deps, topo-ordered)
#   shard_map_json=<object pkg->shard>
#   slots=<num>
set -euo pipefail

root="$(cd "$(dirname "$0")/../.." && pwd)"
slots="${RSTL_SLOTS:-16}"

json_str() { printf '%s' "$1" | sed 's/\\/\\\\/g; s/"/\\"/g'; }

# name_of[dir] = pkgname ; dir_of[pkgname] = dir
declare -A name_of dir_of
for d in "$root"/pkgbuilds/*/; do
  pkg=$(basename "$d")
  name=$(bash -c '. "$1"; printf "%s" "${pkgname:-}"' bash "$d/PKGBUILD")
  [ -n "$name" ] || { echo "enumerate.sh: pkgname missing in $d" >&2; exit 1; }
  name_of[$pkg]=$name
  dir_of[$name]=$pkg
done

# deps_of[pkg] = space-separated *in-repo* dependency names (depends+makedepends)
declare -A deps_of
for pkg in "${!name_of[@]}"; do
  d="$root/pkgbuilds/$pkg/PKGBUILD"
  mapfile -t deps < <(bash -c '. "$1"; printf "%s\n" "${depends[@]:-}" "${makedepends[@]:-}"' bash "$d" | sed '/^$/d')
  rdeps=()
  for dep in "${deps[@]}"; do
    n=${dep%%[<>!=]*}
    [ -n "${dir_of[$n]:-}" ] || continue
    rdeps+=("$n")
  done
  deps_of[$pkg]="${rdeps[*]}"
done

# topological sort (Kahn): repeatedly emit packages whose in-repo deps are done
pkgs=( "${!name_of[@]}" )
order=()
declare -A done_pkg
while [ "${#order[@]}" -lt "${#pkgs[@]}" ]; do
  progress=0
  for pkg in "${pkgs[@]}"; do
    [ -n "${done_pkg[$pkg]:-}" ] && continue
    unmet=0
    for d in ${deps_of[$pkg]:-}; do
      [ -n "${done_pkg[$d]:-}" ] || { unmet=1; break; }
    done
    if [ "$unmet" -eq 0 ]; then
      order+=("$pkg")
      done_pkg[$pkg]=1
      progress=1
    fi
  done
  if [ "$progress" -eq 0 ]; then
    echo "enumerate.sh: circular in-repo dependency detected" >&2
    exit 1
  fi
done

# shard assignment — keep in-repo dependency chains on the same shard so a
# build can install its deps locally instead of polling/downloading another
# shard's artifact (see .github/workflows/build.yml):
#   + direct in-repo dependencies score highest (they must be built first)
#   + packages sharing a dependency get a smaller bonus to keep families close
#   + at most MAX_PER_SLOT packages per slot (best effort), ties broken by
#     lighter slot load and round-robin start from the topo index
max_per_slot=${MAX_PER_SLOT:-8}

# shared[pkg] = packages sharing at least one in-repo dependency with pkg.
declare -A shared
for p in "${order[@]}"; do
  [ -n "${deps_of[$p]:-}" ] || continue
  list=""
  for q in "${order[@]}"; do
    [ "$q" = "$p" ] && continue
    for d in ${deps_of[$p]:-}; do
      case " ${deps_of[$q]:-} " in
        *" $d "*) list+=" $q "; break ;;
      esac
    done
  done
  shared[$p]=$list
done

# affinity_of <pkg> <slot> -> score printed to stdout
affinity_of() {
  local p=$1 n=$2 score=0 q
  for q in ${deps_of[$p]:-}; do
    case " ${slot_pkgs[$n]:-} " in
      *" $q "*) score=$((score + 10)) ;;
    esac
  done
  for q in ${shared[$p]:-}; do
    case " ${slot_pkgs[$n]:-} " in
      *" $q "*) score=$((score + 1)) ;;
    esac
  done
  printf '%s' "$score"
}

declare -A shard_of slot_pkgs slot_count
for i in "${!order[@]}"; do
  p="${order[$i]}"
  start=$(( i % slots ))
  pick=""
  pickscore=-1
  pickcount=999
  for (( k=0; k<slots; k++ )); do
    n=$(( (start + k) % slots ))
    c=${slot_count[$n]:-0}
    [ "$c" -lt "$max_per_slot" ] || continue
    score=$(affinity_of "$p" "$n")
    if [ "$score" -gt "$pickscore" ] || { [ "$score" -eq "$pickscore" ] && [ "$c" -lt "$pickcount" ]; }; then
      pickscore=$score
      pickcount=$c
      pick=$n
    fi
  done
  # best-effort cap: if every slot is at the limit, relax it and keep the
  # strongest dependency affinity (lighter load breaks ties).
  if [ -z "$pick" ]; then
    pickscore=-1
    pickcount=999
    for (( k=0; k<slots; k++ )); do
      n=$(( (start + k) % slots ))
      c=${slot_count[$n]:-0}
      score=$(affinity_of "$p" "$n")
      if [ "$score" -gt "$pickscore" ] || { [ "$score" -eq "$pickscore" ] && [ "$c" -lt "$pickcount" ]; }; then
        pickscore=$score
        pickcount=$c
        pick=$n
      fi
    done
  fi
  [ -n "$pick" ] || { echo "enumerate.sh: no slot with capacity for $p" >&2; exit 1; }
  shard_of[$p]=$pick
  slot_pkgs[$pick]="${slot_pkgs[$pick]:-} $p "
  slot_count[$pick]=$(( ${slot_count[$pick]:-0} + 1 ))
done

packages_json='['
shard_map_json='{'
first_pkg=1
for p in "${order[@]}"; do
  [ "$first_pkg" -eq 1 ] || { packages_json+=','; shard_map_json+=','; }
  packages_json+="{\"pkg\":\"$(json_str "$p")\",\"deps\":["
  first=1
  for d in ${deps_of[$p]:-}; do
    [ "$first" -eq 1 ] || packages_json+=','
    packages_json+="\"$(json_str "$d")\""
    first=0
  done
  packages_json+=']}'
  shard_map_json+="\"$(json_str "$p")\":\"${shard_of[$p]}\""
  first_pkg=0
done
if [ "${#order[@]}" -eq 0 ]; then
  packages_json='[]'
  shard_map_json='{}'
fi
packages_json+=']'
shard_map_json+='}'

echo "packages_json=$packages_json"
echo "shard_map_json=$shard_map_json"
echo "slots=$slots"