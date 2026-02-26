from pathlib import Path
from generate import Student, chunk, sort_students, read_students, generate_pdf


def test_sort_students_by_nombre_then_apellidos():
    students = [
        Student("Carlos", "Zeta"),
        Student("Ana", "Bravo"),
        Student("Ana", "Alfa"),
    ]
    s = sort_students(students)
    assert [(x.nombre, x.apellidos) for x in s] == [
        ("Ana", "Alfa"),
        ("Ana", "Bravo"),
        ("Carlos", "Zeta"),
    ]


def test_chunk_groups_of_8():
    students = [Student(f"N{i}", f"A{i}") for i in range(17)]
    groups = chunk(students, 8)
    assert list(map(len, groups)) == [8, 8, 1]


def test_read_students_semicolon(tmp_path: Path):
    csvp = tmp_path / "a.csv"
    csvp.write_text("Nombre;Apellido(s)\nPikachu;Aurelius\n", encoding="utf-8")
    students = read_students(csvp)
    assert len(students) == 1
    assert students[0].nombre == "Pikachu"
    assert students[0].apellidos == "Aurelius"


def test_generate_pdf_creates_file(tmp_path: Path):
    out = tmp_path / "firmas.pdf"
    students = [Student("Ana", "Bravo"), Student("Carlos", "Zeta")]
    generate_pdf(students, out, "Prueba")
    assert out.exists()
    assert out.stat().st_size > 0