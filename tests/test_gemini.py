import backend.services.gemini_service as gemini_service


def test_assignment_generation_cleans_markdown(monkeypatch):
    captured = {}

    def fake_call(prompt):
        captured["prompt"] = prompt
        return "### Introduction\nThis is **clear** and `precise`.", "mock-model"

    monkeypatch.setattr(gemini_service, "call_gemini", fake_call)

    answer, model = gemini_service.generate_assignment_solution(
        course_name="Database Systems",
        assignment_title="Normalization",
        instructions="Explain 1NF, 2NF, and 3NF.",
    )

    assert answer == "Introduction\nThis is clear and precise."
    assert model == "mock-model"
    assert "Keep ordinary written answers around 40-60 words" not in captured["prompt"]
    assert "word limit" in captured["prompt"]
    assert "Do not add filler" in captured["prompt"]


def test_project_knowledge_is_added_only_for_project_questions(monkeypatch):
    captured = []

    def fake_call(prompt):
        captured.append(prompt)
        return "LMSFlow AI uses FastAPI.", "mock-model"

    monkeypatch.setattr(gemini_service, "call_gemini", fake_call)

    gemini_service.chat_with_assignment(
        "Database Systems", "Normalization", "Explain normal forms.",
        [{"role": "user", "content": "Who developed LMSFlow AI?"}],
    )
    assert "verified project context" in captured[-1]
    assert "Sanjog" in captured[-1]

    gemini_service.chat_with_assignment(
        "Database Systems", "Normalization", "Explain normal forms.",
        [{"role": "user", "content": "Explain 2NF in simple terms."}],
    )
    assert "verified project context" not in captured[-1]


def test_project_help_uses_verified_project_knowledge(monkeypatch):
    captured = {}

    def fake_call(prompt):
        captured["prompt"] = prompt
        return "It uses FastAPI.", "mock-model"

    monkeypatch.setattr(gemini_service, "call_gemini", fake_call)
    answer, model = gemini_service.answer_project_question("Which backend framework is used?")

    assert answer == "It uses FastAPI."
    assert model == "mock-model"
    assert "FastAPI" in captured["prompt"]
    assert "Do not guess or invent capabilities" in captured["prompt"]
