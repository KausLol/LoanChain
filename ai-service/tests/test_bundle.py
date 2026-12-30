from fastapi.testclient import TestClient
from app.main import app
from app.core.chain import compute_keccak256
from tests.pdf_helpers import (
    render_text_pdf,
    aadhaar_lines,
    pan_lines,
    salary_slip_lines,
    bank_statement_lines,
)

client = TestClient(app)

def test_authentic_bundle_1_verified():
    id_bytes = render_text_pdf(aadhaar_lines())
    sal_bytes = render_text_pdf(salary_slip_lines())
    stmt_bytes = render_text_pdf(bank_statement_lines())

    h_id = compute_keccak256(id_bytes)
    h_sal = compute_keccak256(sal_bytes)
    h_stmt = compute_keccak256(stmt_bytes)

    response = client.post(
        "/v1/verify/bundle",
        files=[
            ("files", ("aadhaar.pdf", id_bytes, "application/pdf")),
            ("files", ("salary_slip.pdf", sal_bytes, "application/pdf")),
            ("files", ("bank_statement.pdf", stmt_bytes, "application/pdf")),
        ],
        data={
            "docIds": f"{h_id},{h_sal},{h_stmt}",
            "docTypes": "2,0,1",
            "loanId": 101,
            "loanAmount": 0.5,
            "tenure": 24,
            "interestRate": 850,
            "skip_chain_check": True,
        },
    )
    assert response.status_code == 200, response.text
    bundle = response.json()
    assert bundle["verdict"] == 0
    assert bundle["verdict_label"] == "Approved"
    assert bundle["suggested_action"] == "MarkDocsVerified"
    assert len(bundle["doc_results"]) == 3
    assert bundle.get("affordability") is not None
    assert bundle["affordability"]["is_affordable"] is True
    assert "Verified monthly income" in bundle["affordability"]["summary"]

    passed_rules = {c["rule_id"] for c in bundle["bundle_checks"] if c["passed"]}
    assert "BUNDLE_NAME_MATCH_ID_SLIP" in passed_rules
    assert "BUNDLE_NAME_MATCH_ID_STATEMENT" in passed_rules
    assert "BUNDLE_SALARY_CREDIT_MATCH" in passed_rules

def test_authentic_bundle_2_verified():
    id_bytes = render_text_pdf(pan_lines())
    sal_bytes = render_text_pdf(salary_slip_lines())
    stmt_bytes = render_text_pdf(bank_statement_lines())

    h_id = compute_keccak256(id_bytes)
    h_sal = compute_keccak256(sal_bytes)
    h_stmt = compute_keccak256(stmt_bytes)

    response = client.post(
        "/v1/verify/bundle",
        files=[
            ("files", ("pan.pdf", id_bytes, "application/pdf")),
            ("files", ("salary_slip.pdf", sal_bytes, "application/pdf")),
            ("files", ("bank_statement.pdf", stmt_bytes, "application/pdf")),
        ],
        data={
            "docIds": f"{h_id},{h_sal},{h_stmt}",
            "docTypes": "3,0,1",
            "loanId": 102,
            "skip_chain_check": True,
        },
    )
    assert response.status_code == 200, response.text
    bundle = response.json()
    assert bundle["verdict"] == 0
    assert bundle.get("affordability") is not None
    assert bundle["suggested_action"] == "MarkDocsVerified"

def test_mismatched_bundle_rejected():
    sal_bytes = render_text_pdf(salary_slip_lines(employee_name="Kavya Nair"))
    stmt_bytes = render_text_pdf(
        bank_statement_lines(
            account_holder="Rohan Verma",
            opening="18000.00",
            credits="47000.00",
            debits="19100.00",
            closing="45900.00",
            salary_credit="47000.00",
            final_balance="45900.00",
        )
    )

    h_sal = compute_keccak256(sal_bytes)
    h_stmt = compute_keccak256(stmt_bytes)

    response = client.post(
        "/v1/verify/bundle",
        files=[
            ("files", ("salary_slip.pdf", sal_bytes, "application/pdf")),
            ("files", ("bank_statement.pdf", stmt_bytes, "application/pdf")),
        ],
        data={
            "docIds": f"{h_sal},{h_stmt}",
            "docTypes": "0,1",
            "loanId": 103,
            "skip_chain_check": True,
        },
    )
    assert response.status_code == 200, response.text
    bundle = response.json()
    assert bundle["verdict"] == 2
    assert bundle["suggested_action"] == "RequestMoreDocs"

    failed_reasons = bundle["action_reasons"]
    assert any("NAME_MISMATCH" in r or "Name" in r or "SALARY_CREDIT_MISMATCH" in r for r in failed_reasons)
