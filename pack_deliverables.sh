#!/usr/bin/env bash
set -euo pipefail

# Empaquetado plano en ZIP para la entrega de Práctica 3 (Grupo L · Upper_Snake) con verificación SHA-256.
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

PDF_SRC="${ROOT_DIR}/_book/Grupo_L_Memoria_Practica_3_V1.0.pdf"
PDF_NAME="Grupo_L_Memoria_Practica_3_V1.0.pdf"
POD_SRC="${ROOT_DIR}/projectlibre/native/Grupo_L_Planificacion_Practica_3.pod"
POD_NAME="Grupo_L_Planificacion_Practica_3.pod"
ZIP_OUT="${ROOT_DIR}/Grupo_L_Practica_3.zip"

if [[ ! -f "${PDF_SRC}" ]]; then
  echo "ERROR: Falta la memoria compilada: ${PDF_SRC}" >&2
  echo "Compila antes con: quarto render docs --to typst" >&2
  exit 1
fi

if [[ ! -f "${POD_SRC}" ]]; then
  echo "ERROR: Falta el fichero de ProjectLibre: ${POD_SRC}" >&2
  exit 1
fi

STAGING_DIR="$(mktemp -d)"
VERIFY_DIR="$(mktemp -d)"
trap 'rm -rf "${STAGING_DIR}" "${VERIFY_DIR}"' EXIT

cp "${PDF_SRC}" "${STAGING_DIR}/${PDF_NAME}"
cp "${POD_SRC}" "${STAGING_DIR}/${POD_NAME}"

rm -f "${ZIP_OUT}"
zip -j -9 "${ZIP_OUT}" "${STAGING_DIR}"/*

echo ""
echo "=== Contenido del paquete plano ==="
unzip -l "${ZIP_OUT}"

echo ""
echo "=== Verificación SHA-256 ==="
unzip -q "${ZIP_OUT}" -d "${VERIFY_DIR}"
for staged in "${STAGING_DIR}"/*; do
  name="$(basename "$staged")"
  h1="$(sha256sum "$staged" | awk '{print $1}')"
  h2="$(sha256sum "${VERIFY_DIR}/${name}" | awk '{print $1}')"
  if [[ "$h1" != "$h2" ]]; then
    echo "ERROR: Discrepancia SHA-256 en ${name}" >&2
    exit 1
  fi
  echo "OK  ${h1}  ${name}"
done

echo ""
echo "Paquete listo para Campus Virtual: ${ZIP_OUT}"
