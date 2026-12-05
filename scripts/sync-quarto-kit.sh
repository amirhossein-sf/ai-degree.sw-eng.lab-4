#!/usr/bin/env bash
# Explicit, reproducible synchronization script for the pinned `quarto-kit` extension.
# Installs `_extensions/quarto-kit/` inside `docs/` from either:
#   - a local Git repository or worktree at an exact Git tag/ref (via `git archive` -> temp zip), or
#   - a remote GitHub `owner/repo` archive at `<ref>` (always normalizing to `_extensions/quarto-kit/`).
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DOCS_DIR="${ROOT_DIR}/docs"
DEFAULT_SOURCE=""
DEFAULT_REF="v0.1.1"
SOURCE="${QUARTO_KIT_SOURCE:-${DEFAULT_SOURCE}}"
REF="${QUARTO_KIT_REF:-${DEFAULT_REF}}"
DRY_RUN=false

expand_home_path() {
  local p="$1"
  case "$p" in
    '${HOME}'/*) printf '%s/%s\n' "${HOME}" "${p#\$\{HOME\}/}" ;;
    '$HOME'/*)   printf '%s/%s\n' "${HOME}" "${p#\$HOME/}" ;;
    '~'/*)       printf '%s/%s\n' "${HOME}" "${p#\~/}" ;;
    *)           printf '%s\n' "$p" ;;
  esac
}

usage() {
  cat <<EOF
Usage: ./scripts/sync-quarto-kit.sh [--dry-run] [--source <path-or-repo>] [--ref <tag-or-commit>]

Synchronizes the pinned quarto-kit extension into docs/_extensions/quarto-kit/.
Defaults (from .copier-answers.yml):
  source: ${SOURCE}
  ref:    ${REF}
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run|--check) DRY_RUN=true; shift ;;
    --source)          SOURCE="${2:?Missing value for --source}"; shift 2 ;;
    --ref)             REF="${2:?Missing value for --ref}"; shift 2 ;;
    -h|--help)         usage; exit 0 ;;
    *)                 echo "Unknown argument: $1" >&2; usage; exit 1 ;;
  esac
done

SOURCE="$(expand_home_path "${SOURCE}")"

if [[ -z "${SOURCE}" ]]; then
  echo "ERROR: Specify a quarto-kit source via --source <path-or-owner/repo> or QUARTO_KIT_SOURCE." >&2
  usage >&2
  exit 1
fi

if [[ ! -d "${DOCS_DIR}" ]]; then
  echo "ERROR: docs/ directory not found at ${DOCS_DIR}" >&2
  exit 1
fi

TMP_DIR=""
cleanup() {
  if [[ -n "${TMP_DIR}" && -d "${TMP_DIR}" ]]; then
    rm -rf "${TMP_DIR}"
  fi
}
trap cleanup EXIT

install_from_zip() {
  local zip_path="$1"
  # Replace existing extension copy only after the new archive is ready (prevents stale files)
  rm -rf "${DOCS_DIR}/_extensions/quarto-kit"
  (cd "${DOCS_DIR}" && quarto add "${zip_path}" --no-prompt)
}

if [[ -d "${SOURCE}" ]] && git -C "${SOURCE}" rev-parse --git-dir >/dev/null 2>&1; then
  RESOLVED_COMMIT="$(git -C "${SOURCE}" rev-parse --verify "${REF}^{commit}" 2>/dev/null || true)"
  if [[ -z "${RESOLVED_COMMIT}" ]]; then
    echo "ERROR: Ref '${REF}' not found in local git repo '${SOURCE}'." >&2
    exit 1
  fi
  echo "Source (local git) : ${SOURCE}"
  echo "Pinned ref         : ${REF} (${RESOLVED_COMMIT:0:10})"
  echo "Target directory   : ${DOCS_DIR}/_extensions/quarto-kit"

  if [[ "${DRY_RUN}" == "true" ]]; then
    echo "[DRY-RUN] Would export '${REF}' via git archive and install cleanly into ${DOCS_DIR}/_extensions/quarto-kit."
    exit 0
  fi

  TMP_DIR="$(mktemp -d)"
  ZIP_PATH="${TMP_DIR}/quarto-kit-${REF}.zip"
  git -C "${SOURCE}" archive --format=zip --prefix="quarto-kit/" "${REF}" -o "${ZIP_PATH}"
  install_from_zip "${ZIP_PATH}"
else
  ARCHIVE_URL="https://github.com/${SOURCE}/archive/${REF}.zip"
  echo "Source (remote)    : ${SOURCE}@${REF}"
  echo "Archive URL        : ${ARCHIVE_URL}"
  echo "Target directory   : ${DOCS_DIR}/_extensions/quarto-kit"

  if [[ "${DRY_RUN}" == "true" ]]; then
    echo "[DRY-RUN] Would download '${ARCHIVE_URL}' and install cleanly into ${DOCS_DIR}/_extensions/quarto-kit."
    exit 0
  fi

  TMP_DIR="$(mktemp -d)"
  ZIP_PATH="${TMP_DIR}/quarto-kit-${REF}.zip"
  if command -v curl >/dev/null 2>&1; then
    curl -fsSL "${ARCHIVE_URL}" -o "${ZIP_PATH}"
  elif command -v gh >/dev/null 2>&1; then
    gh api "repos/${SOURCE}/zipball/${REF}" > "${ZIP_PATH}"
  else
    echo "ERROR: Neither curl nor gh is available to fetch '${ARCHIVE_URL}'." >&2
    exit 1
  fi
  install_from_zip "${ZIP_PATH}"
fi

echo "Done. Verified extension manifest:"
grep -E '^(title|version):' "${DOCS_DIR}/_extensions/quarto-kit/_extension.yml" 2>/dev/null || {
  echo "ERROR: Expected manifest missing at ${DOCS_DIR}/_extensions/quarto-kit/_extension.yml" >&2
  exit 1
}
