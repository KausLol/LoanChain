import json
from pathlib import Path
import io
import pypdf
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from tests.pdf_helpers import render_text_pdf, salary_slip_lines, bank_statement_lines

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
FIXTURES_DIR = REPO_ROOT / "ai-service" / "tests" / "fixtures" / "tampered"

def make_tampered_fixtures():
    FIXTURES_DIR.mkdir(parents=True, exist_ok=True)

    tampered_sal_bytes = render_text_pdf(salary_slip_lines(net_pay="48000.00"))
    out_pdf = FIXTURES_DIR / "tampered_salary_arith.pdf"
    out_pdf.write_bytes(tampered_sal_bytes)

    sidecar = {
        "fixture": "tampered_salary_arith.pdf",
        "description": "Salary slip where net salary does not equal gross minus deductions",
        "expected_verdict": 2,
        "expected_reasons": ["ARITH_NET_MISMATCH"],
    }
    (FIXTURES_DIR / "tampered_salary_arith.json").write_text(json.dumps(sidecar, indent=2))

    clean_sal_bytes = render_text_pdf(salary_slip_lines())
    reader = pypdf.PdfReader(io.BytesIO(clean_sal_bytes))
    writer = pypdf.PdfWriter()
    writer.append(reader)
    writer.add_metadata({
        "/Producer": "Adobe Photoshop 2026 (Windows)",
        "/Creator": "Canva Document Editor",
        "/CreationDate": "D:20260101120000+05'30'",
        "/ModDate": "D:20261028120000+05'30'",
    })
    out_meta = FIXTURES_DIR / "tampered_metadata_editor.pdf"
    with open(out_meta, "wb") as f:
        writer.write(f)

    sidecar_meta = {
        "fixture": "tampered_metadata_editor.pdf",
        "description": "Salary slip created or edited in Photoshop / Canva",
        "expected_verdict": 1,
        "expected_reasons": ["META_EDITOR_PRODUCER"],
    }
    (FIXTURES_DIR / "tampered_metadata_editor.json").write_text(json.dumps(sidecar_meta, indent=2))

    tampered_stmt_bytes = render_text_pdf(
        bank_statement_lines(closing="73300.00", final_balance="73300.00")
    )
    out_stmt = FIXTURES_DIR / "tampered_statement_running_bal.pdf"
    out_stmt.write_bytes(tampered_stmt_bytes)

    sidecar_stmt = {
        "fixture": "tampered_statement_running_bal.pdf",
        "description": "Bank statement with a forged balance row that breaks arithmetic continuity",
        "expected_verdict": 2,
        "expected_reasons": ["RUNNING_BALANCE_DISCONTINUITY"],
    }
    (FIXTURES_DIR / "tampered_statement_running_bal.json").write_text(json.dumps(sidecar_stmt, indent=2))

    sidecar_mismatch = {
        "fixture": "mismatched_bundle",
        "doc1": "salary_slip (Kavya Nair, LumenArc Systems)",
        "doc2": "bank_statement (Rohan Verma, Horizon Bank)",
        "expected_bundle_verdict": 2,
        "expected_bundle_reasons": ["NAME_MISMATCH", "SALARY_CREDIT_MISMATCH"],
    }
    (FIXTURES_DIR / "mismatched_bundle.json").write_text(json.dumps(sidecar_mismatch, indent=2))

if __name__ == "__main__":
    make_tampered_fixtures()
