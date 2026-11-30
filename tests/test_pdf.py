import os

from backend.config import settings
from backend.services.pdf_service import build_assignment_pdf


def test_pdf_generation_and_validation_uses_assignment_filename(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "PDFS_DIR", tmp_path)
    course = "Software Architecture"
    title = "Microservices Design Patterns"
    markdown = """Microservices Design Patterns

Executive Summary
This report analyzes event-driven microservice architectures.

Key Requirements
- Scalability
- Fault isolation
- Asynchronous messaging

```python
def process_event(event):
    print("Event handled:", event)
```
"""
    filename = "student/assignment/unique/assignment.pdf"
    abs_path, size = build_assignment_pdf(
        course_name=course,
        assignment_title=title,
        solution_markdown=markdown,
        output_filename=filename,
        student_info="Verified Test Student",
    )

    assert os.path.exists(abs_path)
    assert size > 0
    assert os.path.basename(abs_path) == "assignment.pdf"
    assert abs_path.startswith(str(tmp_path))
    with open(abs_path, "rb") as pdf_file:
        assert pdf_file.read(5) == b"%PDF-"


def test_pdf_rejects_path_traversal(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "PDFS_DIR", tmp_path)
    try:
        build_assignment_pdf(
            course_name="Course",
            assignment_title="Assignment",
            solution_markdown="Text",
            output_filename="../outside.pdf",
        )
    except ValueError as exc:
        assert "Invalid PDF output path" in str(exc)
    else:
        raise AssertionError("Expected path traversal to be rejected")
