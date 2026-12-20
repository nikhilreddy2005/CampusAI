from scripts.preview_curriculum import rows


def test_semester_and_hours():
    source = """FIRST SEMESTER (July-December)
    5 F UCEST105 ESC UC Algorithmic Thinking with Python 3 0 2 0 5.5 40 60 4 5
    SECOND SEMESTER (January-June)
    5 E PCCST205 PC PC Discrete Mathematics 3 1 0 0 5 40 60 4 4"""
    assert [(r["semester"], r["credits"], r["hours"]) for r in rows(source, "2024")] == [(1,4,5),(2,4,4)]


def test_old_column_order_and_incomplete_rows():
    source = "SEMESTER IV\nT CSL204 OPERATING SYSTEMS LAB 0-0-3 3 2\nA MAT 206 GRAPH THEORY 3-1-0 4"
    row, = rows(source, "2019")
    assert (row["semester"], row["credits"], row["hours"]) == (4,2,3)
