#!/usr/bin/env bash
set -euo pipefail

# Plantilla de empaquetado plano en ZIP para entregas del Grupo L (Upper_Snake).
# Ajustar los nombres y añadir cualquier artefacto adicional en FILES_TO_PACK.
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

PDF_SRC="${ROOT_DIR}/_book/Grupo_L_Memoria_Practica_N_V1.0.pdf"
PDF_NAME="Grupo_L_Memoria_Practica_N_V1.0.pdf"
ZIP_OUT="${ROOT_DIR}/Grupo_L_Practica_N.zip"

if [[ ! -f "${PDF_SRC}" ]]; then
  echo "ERROR: Falta la memoria compilada: ${PDF_SRC}" >&2
  echo "Compila antes con: quarto render docs --to typst" >&2
  exit 1
fi

STAGING_DIR="$(mktemp -d)"
trap 'rm -rf "${STAGING_DIR}"' EXIT

cp "${PDF_SRC}" "${STAGING_DIR}/${PDF_NAME}"
# Ejemplo para añadir otros entregables planos:
# cp "${ROOT_DIR}/ruta/artefacto.png" "${STAGING_DIR}/Grupo_L_Diagrama.png"

rm -f "${ZIP_OUT}"
zip -j -9 "${ZIP_OUT}" "${STAGING_DIR}"/*

echo ""
echo "Paquete generado correctamente: ${ZIP_OUT}"
unzip -l "${ZIP_OUT}"
