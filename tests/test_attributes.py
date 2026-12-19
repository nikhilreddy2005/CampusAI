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

@pytest.mark.parametrize("question,weak,strong", [
    ("Which building code is assigned to workshops?", "Workshops begin in June.", "The workshop building code is D4."),
    ("What is the submission portal for appeals?", "Appeals must be filed in writing.", "Use the appeals portal."),
    ("Which supplier of lab equipment is approved?", "The lab is approved.", "The approved supplier is listed in Appendix B."),
    ("What payment method should I use for registration?", "Registration opens in May.", "Use electronic payment."),
])
def test_compound_focus(question, weak, strong):
    assert not attribute_supported(question, weak)
    assert attribute_supported(question, strong)


def test_language_can_be_implicit():
    assert attribute_supported("Which language is used for teaching?", "The medium of instruction is English.")
