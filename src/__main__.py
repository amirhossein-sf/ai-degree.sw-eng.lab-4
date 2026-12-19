"""Punto de entrada del paquete: ``python -m src`` lanza la GUI Streamlit."""

from __future__ import annotations

import sys
from pathlib import Path

from streamlit.web import cli as streamlit_cli


def main() -> None:
    """Arranca Streamlit sobre ``src/ui/app.py`` con los argumentos dados."""
    app_path = Path(__file__).resolve().parent / "ui" / "app.py"
    sys.argv = [sys.argv[0], "run", str(app_path), *sys.argv[1:]]
    sys.exit(streamlit_cli.main())


if __name__ == "__main__":
    main()
