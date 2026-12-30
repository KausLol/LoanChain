from pathlib import Path
import io
from PIL import Image
from app.core.forensics import analyze_pdf_forensics, perform_image_ela
from tests.pdf_helpers import render_text_pdf, salary_slip_lines

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
FIXTURES_DIR = REPO_ROOT / "ai-service" / "tests" / "fixtures" / "tampered"

def test_authentic_doc_has_no_high_forensic_alerts():
    signals = analyze_pdf_forensics(render_text_pdf(salary_slip_lines()))
    editor_signals = [s for s in signals if s.code in ("META_EDITOR_PRODUCER", "OVERLAY_ARTIFACT_DETECTED")]
    assert len(editor_signals) == 0

def test_tampered_metadata_editor_flagged():
    meta_path = FIXTURES_DIR / "tampered_metadata_editor.pdf"
    assert meta_path.exists()
    signals = analyze_pdf_forensics(meta_path.read_bytes())
    found = any(s.code == "META_EDITOR_PRODUCER" for s in signals)
    assert found is True

def test_image_ela_clean_image():
    img = Image.new("RGB", (200, 200), color="white")
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=95)
    score, sig = perform_image_ela(buf.getvalue())
    assert score is not None
