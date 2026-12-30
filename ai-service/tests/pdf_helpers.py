import fitz

def render_text_pdf(lines: list[str]) -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    y = 50
    for line in lines:
        page.insert_text((50, y), line, fontsize=11, fontname="helv")
        y += 16
        if y > 780:
            page = doc.new_page()
            y = 50
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes

def salary_slip_lines(
    employee_name: str = "Kavya Nair",
    employer: str = "LumenArc Systems Pvt Ltd",
    basic: str = "25000.00",
    hra: str = "15000.00",
    gross: str = "40000.00",
    pf: str = "1800.00",
    ptax: str = "200.00",
    deductions: str = "2000.00",
    net_pay: str = "38000.00",
    pay_period: str = "October 2026",
) -> list[str]:
    return [
        "MONTHLY SALARY SLIP / PAYSLIP",
        f"Employer: {employer}",
        f"Employee Name: {employee_name}",
        "Employee ID: EMP-LAS-4176",
        f"Pay Period: {pay_period}",
        "Payment Date: 31/10/2026",
        "EARNINGS",
        f"Basic Salary {basic}",
        f"House Rent Allowance {hra}",
        f"Gross Earnings: INR {gross}",
        "DEDUCTIONS",
        f"Provident Fund {pf}",
        f"Professional Tax {ptax}",
        f"Total Deductions: INR {deductions}",
        f"Net Pay: INR {net_pay}",
    ]

def bank_statement_lines(
    account_holder: str = "Kavya Nair",
    bank: str = "Silverline Community Bank",
    opening: str = "25000.00",
    credits: str = "46000.00",
    debits: str = "7700.00",
    closing: str = "63300.00",
    salary_credit: str = "38000.00",
    final_balance: str = "63300.00",
) -> list[str]:
    return [
        "BANK ACCOUNT STATEMENT",
        f"Bank: {bank}",
        f"Account Holder: {account_holder}",
        "Account Number: XXXX XXXX 6148",
        "Statement Period: 01/10/2026 to 31/10/2026",
        f"Opening Balance: INR {opening}",
        f"Total Credits: INR {credits}",
        f"Total Debits: INR {debits}",
        f"Closing Balance: INR {closing}",
        "Date Description Amount Balance",
        "05/10/2026 DEBIT Grocery Payment 2000.00 23000.00",
        "10/10/2026 DEBIT Online Shopping 1500.00 21500.00",
        "15/10/2026 CREDIT Freelance Payment 8000.00 29500.00",
        "20/10/2026 DEBIT Electricity Bill 1200.00 28300.00",
        "25/10/2026 DEBIT Utility Transfer 3000.00 25300.00",
        f"31/10/2026 CREDIT Salary Credit {salary_credit} {final_balance}",
    ]

def aadhaar_lines(
    name: str = "Kavya Nair",
    aadhaar_number: str = "9999 9999 0019",
    dob: str = "22/04/1995",
) -> list[str]:
    return [
        "Government of India",
        "Unique Identification Authority of India",
        "Aadhaar",
        "Mera Aadhaar, Meri Pehchan",
        f"Aadhaar Number: {aadhaar_number}",
        f"Name: {name}",
        f"Date of Birth: {dob}",
        "Gender: Female",
        "VID: 9182 7364 5543 2109",
    ]

def pan_lines(
    name: str = "Kavya Nair",
    pan: str = "ABCPE1234F",
    dob: str = "22/04/1995",
) -> list[str]:
    return [
        "INCOME TAX DEPARTMENT",
        "GOVT. OF INDIA",
        f"Permanent Account Number: {pan}",
        f"Name: {name}",
        "Father's Name: Rajesh Nair",
        f"Date of Birth: {dob}",
        "Signature: Verified",
    ]

def employee_id_lines(
    full_name: str = "Kavya Nair",
    organization: str = "LumenArc Systems Pvt Ltd",
    valid_until: str = "31/12/2027",
) -> list[str]:
    return [
        "EMPLOYEE ID CARD",
        "Employee Information",
        f"Full Name: {full_name}",
        f"Organization: {organization}",
        "Employee ID: EMP-LAS-4176",
        "Designation: QA Automation Engineer",
        "Date of Joining: 01/06/2022",
        f"Valid Until: {valid_until}",
    ]
