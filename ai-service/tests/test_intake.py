import pytest
from app.core.intake import validate_file_bytes, IntakeValidationError
from tests.pdf_helpers import render_text_pdf, salary_slip_lines

def test_magic_bytes_detection():
    pdf_bytes = render_text_pdf(salary_slip_lines())
    ft, pages = validate_file_bytes(pdf_bytes)
    assert ft == "pdf"
    assert pages == 1

    with pytest.raises(IntakeValidationError) as exc:
        validate_file_bytes(b"HELLO WORLD PLAIN TEXT")
    assert exc.value.code == "UNSUPPORTED_FORMAT"

def test_hostile_pdf_payload_rejected():
    hostile_pdf = b"%PDF-1.7\n/Launch (calc.exe)\ntrailer\n%%EOF"
    with pytest.raises(IntakeValidationError) as exc:
        validate_file_bytes(hostile_pdf)
    assert exc.value.code == "HOSTILE_PDF_ELEMENT"

    js_pdf = b"%PDF-1.7\n/JavaScript (alert(1))\ntrailer\n%%EOF"
    with pytest.raises(IntakeValidationError) as exc:
        validate_file_bytes(js_pdf)
    assert exc.value.code == "HOSTILE_PDF_ELEMENT"

def test_file_size_limits():
    oversized = b"%PDF-" + b"0" * (11 * 1024 * 1024)
    with pytest.raises(IntakeValidationError) as exc:
        validate_file_bytes(oversized, max_size_mb=10)
    assert exc.value.code == "FILE_TOO_LARGE"
