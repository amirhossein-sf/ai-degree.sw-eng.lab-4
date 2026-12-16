#!/usr/bin/env bash
# check-evidence-manifest.sh — every manifest entry must exist on disk beside the manifest.
# Manifest format: one relative filename per line (first TSV field used); # lines are comments.
# Usage: check-evidence-manifest.sh [--selftest] <manifest.tsv>
set -euo pipefail

check_manifest() {
  local manifest="$1" dir rc=0 line f seen=""
  dir=$(dirname "${manifest}")
  while IFS= read -r line || [ -n "${line}" ]; do
    case "${line}" in
      ''|'#'*) continue ;;
    esac
    f=$(printf '%s' "${line}" | awk -F '\t' '{print $1}' | tr -d '\r')
    [ -n "${f}" ] || continue
    case "${seen}" in
      *"|${f}|"*) echo "[DUPLICATE] ${f}" >&2; rc=1 ;;
    esac
    seen="${seen}|${f}|"
    if [ ! -f "${dir}/${f}" ]; then
      echo "[MISSING] ${dir}/${f}" >&2
      rc=1
    fi
  done < "${manifest}"
  return "${rc}"
}

selftest() {
  local tmp rc=0
  tmp=$(mktemp -d)
  trap "rm -rf ${tmp}" EXIT
  printf 'a.png\nb.png\n' > "${tmp}/manifest.tsv"
  touch "${tmp}/a.png"
  check_manifest "${tmp}/manifest.tsv" >/dev/null 2>&1 && rc=1
  touch "${tmp}/b.png"
  check_manifest "${tmp}/manifest.tsv" >/dev/null 2>&1 || rc=1
  printf 'a.png\na.png\n' > "${tmp}/dup.tsv"
  check_manifest "${tmp}/dup.tsv" >/dev/null 2>&1 && rc=1
  if [ "${rc}" -eq 0 ]; then echo "[PASS] check-evidence-manifest selftest"; else echo "[FAIL] check-evidence-manifest selftest" >&2; fi
  return "${rc}"
}

if [ "${1:-}" = "--selftest" ]; then
  selftest
  exit $?
fi
if [ "$#" -ne 1 ] || [ ! -f "${1:-}" ]; then
  echo "usage: check-evidence-manifest.sh [--selftest] <manifest.tsv>" >&2
  exit 1
fi
check_manifest "$1"
