"""Helpers for loading and syncing the static subject catalog."""

import json
from pathlib import Path

from django.conf import settings

from .models import Materia


SUBJECTS_CATALOG_PATH = Path(settings.BASE_DIR) / "static" / "data" / "materias.json"


def load_default_subjects():
    """Return subject definitions from static/data/materias.json."""
    if not SUBJECTS_CATALOG_PATH.exists():
        return []
    with SUBJECTS_CATALOG_PATH.open("r", encoding="utf-8") as catalog_file:
        data = json.load(catalog_file)
    if not isinstance(data, list):
        return []
    return [
        {
            "nombre": str(item["nombre"]).strip(),
            "semestre": str(item.get("semestre", "")).strip(),
            "facultad": str(item.get("facultad", "")).strip(),
        }
        for item in data
        if isinstance(item, dict) and str(item.get("nombre", "")).strip()
    ]


def get_subject_names():
    """Return subject names in catalog order."""
    return tuple(item["nombre"] for item in load_default_subjects())


def ensure_default_subjects():
    """Create any missing default Materia rows from the static catalog."""
    catalog = load_default_subjects()
    if not catalog:
        return
    existing_names = set(Materia.objects.values_list("nombre", flat=True))
    missing = [
        Materia(
            nombre=item["nombre"],
            semestre=item["semestre"],
            facultad=item["facultad"],
        )
        for item in catalog
        if item["nombre"] not in existing_names
    ]
    if missing:
        Materia.objects.bulk_create(missing)
