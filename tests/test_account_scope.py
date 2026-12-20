from campusai.models import Ask
from campusai.service import Service


def test_password_request_stops_before_search():
    service = Service(retriever=object(), generator=object())
    result = service.ask(Ask(question="What is my portal PASSWORD?", scheme="2024",
                             mode="research", as_of="2026-12-17"))
    assert result.status == "abstained" and result.attempts == 0
    assert not result.claims and not result.retrieved
