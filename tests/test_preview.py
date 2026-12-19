from campusai.preview import focused_excerpt
from campusai.preview import reading_view


def test_reading_view_escapes_evidence_and_keeps_locator():
    quote = "R 8.2 i. Full time students earn 4 credits. ii. Part time students earn 2 credits <script>."
    ref, body = reading_view("What about part-time students?", quote)
    assert ref == "R8.2 (ii)"
    assert body == "Part time students earn <strong>2 credits</strong> &lt;script&gt;."

QUOTE = "R 3.1 i. Applications open in June. ii. Full time students apply online. iii. Part time students apply in person."


def test_focus_preserves_verbatim_text():
    assert focused_excerpt("Where do part-time students apply?", QUOTE) == "iii. Part time students apply in person."


def test_shared_or_ambiguous_terms_keep_context():
    assert focused_excerpt("Where do students apply?", QUOTE) == QUOTE
    assert focused_excerpt("Compare full-time and part-time students", QUOTE) == QUOTE
