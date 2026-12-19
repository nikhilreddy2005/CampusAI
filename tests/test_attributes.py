import pytest
from campusai.attributes import attribute_supported


@pytest.mark.parametrize("question,weak,strong", [
    ("What color is required for the drawing?", "Attach a drawing.", "Use blue for the drawing."),
    ("Which postal service delivers transcripts?", "Apply for a transcript.", "Sent by registered mail."),
    ("How big should text be?", "Submit the paper.", "Use 12-point type."),
    ("How much is the examination fee?", "Pay by 10 June.", "Fee: INR 500."),
    ("How much is the travel allowance?", "Travel is allowed.", "The allowance is 500 rupees."),
])
def test_attribute_evidence(question, weak, strong):
    assert not attribute_supported(question, weak)
    assert attribute_supported(question, strong)


def test_ordinary_duration():
    assert attribute_supported("How much time can I take?", "Six weeks.")
