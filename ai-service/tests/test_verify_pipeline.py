from fastapi.testclient import TestClient
from app.main import app
from app.core.chain import compute_keccak256
from tests.pdf_helpers import (
    render_text_pdf,
    salary_slip_lines,
    bank_statement_lines,
    aadhaar_lines,
    pan_lines,
    employee_id_lines,
)

client = TestClient(app)

def test_health_endpoint():
    res = client.get("/v1/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    assert data["templates_loaded"] >= 6

def test_verify_salary_slip_authentic():
    file_bytes = render_text_pdf(salary_slip_lines())
    doc_hash = compute_keccak256(file_bytes)

    response = client.post(
        "/v1/verify/document",
        files={"file": ("salary_slip.pdf", file_bytes, "application/pdf")},
        data={"docId": doc_hash, "docType": 0, "skip_chain_check": True},
    )
    assert response.status_code == 200, response.text
    result = response.json()
    assert result["verdict"] == 0
    assert result["verdict_label"] == "Approved"
    assert result["confidence_bps"] >= 8000
    assert "ARITH_GROSS_MISMATCH" not in result["reason_codes"]
    assert "ARITH_NET_MISMATCH" not in result["reason_codes"]
    assert result["extracted_fields"]["employee_name"] == "KAVYA NAIR"
    assert result["extracted_fields"]["gross_earnings"] == "₹40,000.00"
    assert result["extracted_fields"]["total_deductions"] == "₹2,000.00"
    assert result["extracted_fields"]["net_pay"] == "₹38,000.00"

def test_verify_salary_slip_second_profile_authentic():
    file_bytes = render_text_pdf(
        salary_slip_lines(
            employee_name="Rohan Verma",
            employer="Horizon Tech Pvt Ltd",
            basic="32000.00",
            hra="18000.00",
            gross="50000.00",
            pf="2500.00",
            ptax="500.00",
            deductions="3000.00",
            net_pay="47000.00",
        )
    )
    doc_hash = compute_keccak256(file_bytes)

    response = client.post(
        "/v1/verify/document",
        files={"file": ("salary_slip_2.pdf", file_bytes, "application/pdf")},
        data={"docId": doc_hash, "docType": 0, "skip_chain_check": True},
    )
    assert response.status_code == 200, response.text
    result = response.json()
    assert result["verdict"] == 0
    assert result["verdict_label"] == "Approved"
    assert result["extracted_fields"]["employee_name"] == "ROHAN VERMA"
    assert result["extracted_fields"]["gross_earnings"] == "₹50,000.00"
    assert result["extracted_fields"]["total_deductions"] == "₹3,000.00"
    assert result["extracted_fields"]["net_pay"] == "₹47,000.00"

def test_verify_bank_statement_authentic():
    file_bytes = render_text_pdf(bank_statement_lines())
    doc_hash = compute_keccak256(file_bytes)

    response = client.post(
        "/v1/verify/document",
        files={"file": ("bank_statement.pdf", file_bytes, "application/pdf")},
        data={"docId": doc_hash, "docType": 1, "skip_chain_check": True},
    )
    assert response.status_code == 200, response.text
    result = response.json()
    assert result["verdict"] == 0
    assert result["verdict_label"] == "Approved"
    assert "ARITH_STATEMENT_TOTALS_MISMATCH" not in result["reason_codes"]
    assert result["extracted_fields"]["account_holder"] == "KAVYA NAIR"
    assert result["extracted_fields"]["opening_balance"] == "₹25,000.00"
    assert result["extracted_fields"]["closing_balance"] == "₹63,300.00"

def test_verify_bank_statement_second_profile_authentic():
    file_bytes = render_text_pdf(
        [
            "BANK ACCOUNT STATEMENT",
            "Bank: Horizon Cooperative Bank",
            "Account Holder: Rohan Verma",
            "Account Number: XXXX XXXX 2002",
            "Statement Period: 01/10/2026 to 31/10/2026",
            "Opening Balance: INR 18000.00",
            "Total Credits: INR 47000.00",
            "Total Debits: INR 19100.00",
            "Closing Balance: INR 45900.00",
            "Date Description Amount Balance",
            "05/10/2026 DEBIT Rent Payment 19100.00 -1100.00",
            "31/10/2026 CREDIT Salary Credit 47000.00 45900.00",
        ]
    )
    doc_hash = compute_keccak256(file_bytes)

    response = client.post(
        "/v1/verify/document",
        files={"file": ("bank_statement_2.pdf", file_bytes, "application/pdf")},
        data={"docId": doc_hash, "docType": 1, "skip_chain_check": True},
    )
    assert response.status_code == 200, response.text
    result = response.json()
    assert result["verdict"] == 0
    assert result["extracted_fields"]["account_holder"] == "ROHAN VERMA"
    assert result["extracted_fields"]["opening_balance"] == "₹18,000.00"
    assert result["extracted_fields"]["closing_balance"] == "₹45,900.00"

def test_verify_aadhaar_authentic():
    file_bytes = render_text_pdf(aadhaar_lines())
    doc_hash = compute_keccak256(file_bytes)

    response = client.post(
        "/v1/verify/document",
        files={"file": ("aadhaar.pdf", file_bytes, "application/pdf")},
        data={"docId": doc_hash, "docType": 2, "skip_chain_check": True},
    )
    assert response.status_code == 200, response.text
    result = response.json()
    assert result["verdict"] == 0
    assert result["extracted_fields"]["full_name"] == "KAVYA NAIR"
    assert "0019" in result["extracted_fields"]["aadhaar_number"]

def test_verify_pan_authentic():
    file_bytes = render_text_pdf(pan_lines())
    doc_hash = compute_keccak256(file_bytes)

    response = client.post(
        "/v1/verify/document",
        files={"file": ("pan.pdf", file_bytes, "application/pdf")},
        data={"docId": doc_hash, "docType": 3, "skip_chain_check": True},
    )
    assert response.status_code == 200, response.text
    result = response.json()
    assert result["verdict"] == 0
    assert result["extracted_fields"]["full_name"] == "KAVYA NAIR"
    assert "ABCPE" in result["extracted_fields"]["pan"]

def test_verify_employee_id_as_other():
    file_bytes = render_text_pdf(employee_id_lines())
    doc_hash = compute_keccak256(file_bytes)

    response = client.post(
        "/v1/verify/document",
        files={"file": ("employee_id.pdf", file_bytes, "application/pdf")},
        data={"docId": doc_hash, "docType": 6, "skip_chain_check": True},
    )
    assert response.status_code == 200, response.text
    result = response.json()
    assert result["verdict"] == 0
    assert result["extracted_fields"]["full_name"] == "KAVYA NAIR"

def test_doctype_mismatch_fails():
    file_bytes = render_text_pdf(bank_statement_lines())
    doc_hash = compute_keccak256(file_bytes)

    response = client.post(
        "/v1/verify/document",
        files={"file": ("bank_statement.pdf", file_bytes, "application/pdf")},
        data={"docId": doc_hash, "docType": 0, "skip_chain_check": True},
    )
    assert response.status_code == 400
    err = response.json()["error"]
    assert err["code"] == "DOCTYPE_MISMATCH"
