#!/usr/bin/env bash
# check-placeholders.sh — fail if deliverable files still contain scaffold placeholders.
# Usage: check-placeholders.sh [--selftest] <file-or-dir>...
# Exit: 0 = clean, 1 = placeholders found, 2 = usage/selftest failure.
set -euo pipefail

PATTERN='\[(Explicar|Completar|Documentar|Listar|Describir|Resumir|Pendiente|Por confirmar|Evento|Resumen|YYYY-MM-DD|[0-9]{4}-[0-9]{2}-[0-9]{2})'
GENERIC='\[[A-ZÁÉÍÓÚÑ][^]]*\]'

scan_file() {
  local f="$1" hits=""
  hits=$(grep -nE "$PATTERN" "$f" 2>/dev/null | grep -vE '\]\(' || true)
  if [ -z "${hits}" ]; then
    hits=$(grep -nE "$GENERIC" "$f" 2>/dev/null | grep -vE '\]\(' || true)
  fi
  if [ -n "${hits}" ]; then
    echo "[PLACEHOLDER] ${f}"
    echo "${hits}" | head -5
    return 1
  fi
  return 0
}

collect() {
  local target failed=0
  for target in "$@"; do
    if [ -d "${target}" ]; then
      while IFS= read -r f; do
        scan_file "${f}" || failed=1
      done < <(find "${target}" -type f \( -name '*.qmd' -o -name '*.md' -o -name '*.yml' \) | sort)
    elif [ -f "${target}" ]; then
      scan_file "${target}" || failed=1
    else
      echo "[MISSING] ${target}" >&2
      failed=1
    fi
  done
  return "${failed}"
}

selftest() {
  local tmp rc=0 f
  tmp=$(mktemp -d)
  trap "rm -rf ${tmp}" EXIT
  printf 'dirty: [Completar durante el Sprint]\n' > "${tmp}/a.qmd"; scan_file "${tmp}/a.qmd" >/dev/null 2>&1 && rc=1
  printf 'dirty: [Describir la arquitectura]\n' > "${tmp}/b.qmd"; scan_file "${tmp}/b.qmd" >/dev/null 2>&1 && rc=1
  printf 'dirty: [YYYY-MM-DD] | [Evento] | [PO / SM / Dev Team] | [Resumen y captura]\n' > "${tmp}/c.qmd"; scan_file "${tmp}/c.qmd" >/dev/null 2>&1 && rc=1
  printf 'dirty: [Pendiente] [Por confirmar: x] [Pendiente PO: Q1]\n' > "${tmp}/d.qmd"; scan_file "${tmp}/d.qmd" >/dev/null 2>&1 && rc=1
  printf 'dirty: [Explicar el alcance]\n' > "${tmp}/e.qmd"; scan_file "${tmp}/e.qmd" >/dev/null 2>&1 && rc=1
  printf 'dirty: [Documentar el proceso]\n' > "${tmp}/f.qmd"; scan_file "${tmp}/f.qmd" >/dev/null 2>&1 && rc=1
  printf 'dirty: [Listar las tareas]\n' > "${tmp}/g.qmd"; scan_file "${tmp}/g.qmd" >/dev/null 2>&1 && rc=1
  printf 'dirty: [Resumir la retrospectiva]\n' > "${tmp}/h.qmd"; scan_file "${tmp}/h.qmd" >/dev/null 2>&1 && rc=1
  printf 'clean: [link](/book/x.html) and US #2 / Task #15 done.\n' > "${tmp}/clean.qmd"; scan_file "${tmp}/clean.qmd" >/dev/null 2>&1 || rc=1
  mkdir -p "${tmp}/tree"; cp "${tmp}/clean.qmd" "${tmp}/tree/ok.qmd"; cp "${tmp}/a.qmd" "${tmp}/tree/bad.qmd"
  collect "${tmp}/tree" >/dev/null 2>&1 && rc=1
  for f in "${tmp}/a.qmd" "${tmp}/b.qmd" "${tmp}/c.qmd" "${tmp}/d.qmd" "${tmp}/e.qmd" "${tmp}/f.qmd" "${tmp}/g.qmd" "${tmp}/h.qmd"; do [ -f "${f}" ] || rc=1; done
  if [ "${rc}" -eq 0 ]; then echo "[PASS] check-placeholders selftest"; else echo "[FAIL] check-placeholders selftest" >&2; fi
  return "${rc}"
}

if [ "${1:-}" = "--selftest" ]; then
  selftest
  exit $?
fi
if [ "$#" -lt 1 ]; then
  echo "usage: check-placeholders.sh [--selftest] <file-or-dir>..." >&2
  exit 2
fi
collect "$@"
