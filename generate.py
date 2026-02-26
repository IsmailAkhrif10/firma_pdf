from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas


@dataclass(frozen=True)
class Student:
    nombre: str
    apellidos: str


def _norm(s: str) -> str:
    s = s.strip().lower()
    s = re.sub(r"\s+", " ", s)
    s = (s.replace("á", "a").replace("é", "e").replace("í", "i")
           .replace("ó", "o").replace("ú", "u"))
    return s


def read_students(csv_path: str | Path) -> List[Student]:
    """
    Lee CSV con columnas Nombre y Apellidos/Apellido(s).
    Auto-detecta separador ';' o ','.
    """
    csv_path = Path(csv_path)
    if not csv_path.exists():
        raise FileNotFoundError(csv_path)

    raw = csv_path.read_text(encoding="utf-8-sig")
    delimiter = ";" if raw.count(";") >= raw.count(",") else ","

    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f, delimiter=delimiter)
        headers = next(reader)
        headers_clean = [_norm(h) for h in headers]

        def find_idx(cands: list[str]) -> int | None:
            for c in cands:
                c = _norm(c)
                if c in headers_clean:
                    return headers_clean.index(c)
            return None

        i_nombre = find_idx(["nombre", "name"])
        i_ap = find_idx(["apellidos", "apellido(s)", "apellido", "surname", "lastname"])

        if i_nombre is None or i_ap is None:
            raise ValueError(f"Encabezados no válidos. Encontrados: {headers}")

        students: List[Student] = []
        for row in reader:
            if not row:
                continue
            while len(row) <= max(i_nombre, i_ap):
                row.append("")
            nombre = row[i_nombre].strip()
            apellidos = row[i_ap].strip()
            if nombre or apellidos:
                students.append(Student(nombre, apellidos))

    return students


def sort_students(students: Iterable[Student]) -> List[Student]:
    # Ordenados por NOMBRE alfabéticamente (y apellidos como desempate)
    return sorted(students, key=lambda s: (s.nombre.lower(), s.apellidos.lower()))


def chunk(students: List[Student], n: int = 8) -> List[List[Student]]:
    # Grupos de 8
    return [students[i:i + n] for i in range(0, len(students), n)]


def generate_pdf(students: List[Student], out_pdf: str | Path, title: str) -> None:
    # PDF A4
    out_pdf = Path(out_pdf)
    c = canvas.Canvas(str(out_pdf), pagesize=A4)
    width, height = A4

    students_sorted = sort_students(students)
    groups = chunk(students_sorted, 8)

    margin_x = 15 * mm
    margin_y = 15 * mm
    y_top = height - margin_y

    # columnas: Nombre, Apellidos, Lunes, Jueves
    col_widths = [45 * mm, 70 * mm, 35 * mm, 35 * mm]
    x_cols = [margin_x]
    for w in col_widths[:-1]:
        x_cols.append(x_cols[-1] + w)

    row_h = 10 * mm
    dia1, dia2 = "Lunes", "Jueves"

    for page_idx, grp in enumerate(groups, start=1):
        # Encabezado
        c.setFont("Helvetica-Bold", 14)
        c.drawString(margin_x, y_top, title)

        c.setFont("Helvetica", 10)
        c.drawString(margin_x, y_top - 6 * mm, f"Página {page_idx} / {len(groups)}")

        # Cabecera tabla
        y = y_top - 18 * mm
        headers = ["Nombre", "Apellidos", dia1, dia2]
        c.setFont("Helvetica-Bold", 10)
        for i, htxt in enumerate(headers):
            c.drawString(x_cols[i], y, htxt)
        c.line(margin_x, y - 2 * mm, width - margin_x, y - 2 * mm)

        # Filas
        y -= row_h
        c.setFont("Helvetica", 10)
        for st in grp:
            c.drawString(x_cols[0], y, st.nombre)
            c.drawString(x_cols[1], y, st.apellidos)

            # cajas de firma
            box_y = y - 3 * mm
            c.rect(x_cols[2], box_y, col_widths[2] - 5 * mm, 8 * mm, stroke=1, fill=0)
            c.rect(x_cols[3], box_y, col_widths[3] - 5 * mm, 8 * mm, stroke=1, fill=0)

            y -= row_h

        c.showPage()

    c.save()


if __name__ == "__main__":
    csv_file = r"C:\Users\akhri\Downloads\firma_pdf\pokemons_participantes_curso.csv"
    out_pdf = "hoja_de_firmas.pdf"

    students = read_students(csv_file)
    generate_pdf(students, out_pdf, "Hoja de firmas - Participantes del curso")

    print(f"PDF generado: {out_pdf}")