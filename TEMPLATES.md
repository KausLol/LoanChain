# Supported Document Templates

The AI verification service validates uploaded files against YAML templates stored in [ai-service/templates/defaults/](ai-service/templates/defaults/).

## File and layout requirements

- **Formats**: PDF, PNG, or JPEG (`MAX_UPLOAD_SIZE_MB=10`, `MAX_PAGES=20` by default).
- **PDF restrictions**: Encrypted PDFs and PDFs containing `/Launch`, `/JavaScript`, `/JS`, or `/EmbeddedFiles` are rejected.
- **Text extraction**: Selectable text PDFs are read with PyMuPDF. Pages with fewer than 50 characters and image uploads fall back to Tesseract OCR (`pytesseract`) if installed.
- **Field layout**: Fields are matched case-insensitively as `Label: Value` on one line, or with the label on one line and the value on the following line.
- **Template matching**: Each template defines anchor keyword groups. For every document type except `Other` (`6`), at least half of the anchor groups must appear in the text or verification fails with `DOCTYPE_MISMATCH`.
- **Forensic checks**: PDFs are checked for graphics editor metadata (`Photoshop`, `Canva`, `GIMP`, etc.), incremental `%%EOF` updates, outlier fonts, and whiteout/redaction rectangles.

## Supported document types

| `docType` | Frontend label | Template ID |
|---:|---|---|
| `0` | Salary Slip | `salary_slip.default` |
| `1` | Bank Statement | `bank_statement.default` |
| `2` | Aadhaar Card | `id_aadhaar.default` |
| `3` | PAN Card | `id_pan.default` |
| `4` | Address Proof | `address_proof.default` |
| `5` | IT Return | `it_return.default` |
| `6` | Other (Employee ID or generic) | `id_employee.default` / `other.default` |

---

## 0. Salary Slip (`salary_slip.default`)

- **Anchors** (2 groups):
  1. `salary slip`, `payslip`, `pay slip`, `salary statement`
  2. `earnings`, `deductions`, `net pay`, `net salary`, `gross earnings`, `basic salary`
- **Required fields**:
  - `employee_name`: `Employee Name`, `Name of Employee`, `Full Name`, `Employee`
  - `employer_name`: `Company Name`, `Company`, `Employer`, `Organisation`, `Organization`
  - `pay_period`: `Pay Period`, `Month`, `Salary Month`, `Period`
  - `gross_earnings`: `Gross Earnings`, `Gross Salary`, `Total Earnings`, `Total Gross`
  - `total_deductions`: `Total Deductions`, `Gross Deductions`, `Total Deduction`
  - `net_pay`: `Net Salary Payable`, `Net Pay`, `Net Salary`, `Take Home`, `Net Amount`
- **Optional fields**: `employee_id`, `designation`, `department`, `payment_date`, `pan`, `bank_account`, `net_pay_words`
- **Tables**: `Earnings` and `Deductions` sections with component/amount rows (`Component 25000.00` or component and amount on consecutive lines).
- **Rules**:
  - `ARITH_GROSS_SUM` (blocking): sum of `Earnings` rows matches `gross_earnings` within `1.00`.
  - `ARITH_NET` (blocking): `gross_earnings - total_deductions` matches `net_pay` within `1.00`.
  - `RECENT_PAY_PERIOD` (non-blocking): `pay_period` within 6 months.

## 1. Bank Statement (`bank_statement.default`)

- **Anchors** (2 groups):
  1. `bank statement`, `account statement`, `statement of account`
  2. `opening balance`, `closing balance`, `debit`, `credit`, `balance`, `account holder`
- **Required fields**:
  - `bank_name`: `Bank Name`, `Bank`, `Financial Institution`
  - `account_holder`: `Account Holder`, `Customer Name`, `Account Name`, `Name`
  - `account_number`: `Account Number`, `A/C Number`, `Account No`, `A/C No`
  - `statement_period`: `Statement Period`, `Period`, `Statement Duration`
  - `opening_balance`: `Opening Balance`, `Opening Bal`, `Brought Forward`, `OB`
  - `total_credits`: `Total Credits`, `Credit Total`, `Credits Total`, `Total Credit`
  - `total_debits`: `Total Debits`, `Debit Total`, `Debits Total`, `Total Debit`
  - `closing_balance`: `Closing Balance`, `Closing Bal`, `Carried Forward`, `CB`
- **Optional fields**: `branch`, `account_type`, `currency`
- **Transactions table**: Header line containing `Date`, `Description`, and `Balance`, followed by rows formatted as:
  `DD/MM/YYYY <description containing CREDIT or DEBIT> <amount> <balance>`
- **Rules**:
  - `ARITH_STATEMENT_TOTALS` (blocking): `opening_balance + total_credits - total_debits` matches `closing_balance` within `1.00`.
  - `RUNNING_BALANCE_CONTINUITY` (blocking): each transaction balance matches `previous_balance + credit - debit` within `1.00`.

## 2. Aadhaar Card (`id_aadhaar.default`)

- **Anchors** (2 groups):
  1. `unique identification authority of india`, `uidai`, `aadhaar`, `government of india`
  2. `mera aadhaar`, `enrolment`, `dob`, `gender`, `vid`, `help@uidai.gov.in`
- **Required fields**:
  - `aadhaar_number`: `Aadhaar Number`, `Aadhaar No`, `UID`, `12 Digit Aadhaar Number`
  - `full_name`: `Name`, `Full Name`
  - `dob`: `Date of Birth`, `DOB`, `Year of Birth`, `YOB`
- **Optional fields**: `gender`
- **Rules**:
  - `AADHAAR_VERHOEFF_CHECKSUM` (blocking): 12-digit number must pass the Verhoeff checksum.

## 3. PAN Card (`id_pan.default`)

- **Anchors** (2 groups):
  1. `income tax department`, `permanent account number`, `pan card`, `govt. of india`
  2. `father's name`, `date of birth`, `pan`, `signature`, `permanent account number card`
- **Required fields**:
  - `pan`: `Permanent Account Number`, `PAN`, `PAN No`, `Card Number` (format `^[A-Z]{5}[0-9]{4}[A-Z]$`)
  - `full_name`: `Name`, `Full Name`, `Cardholder Name`
  - `dob`: `Date of Birth`, `DOB`, `Birth Date`
- **Optional fields**: `fathers_name`
- **Rules**:
  - `PAN_SYNTAX_VALID` (blocking): matches Indian 10-character PAN format.

## 4. Address Proof (`address_proof.default`)

- **Anchors** (2 groups):
  1. `utility bill`, `electricity bill`, `water bill`, `telephone bill`, `gas bill`, `proof of address`
  2. `consumer number`, `billing period`, `bill date`, `service address`, `consumer address`
- **Required fields**:
  - `resident_name`: `Consumer Name`, `Name`, `Customer Name`, `Resident`
  - `service_address`: `Service Address`, `Premises`, `Consumer Address`, `Address`
  - `bill_date`: `Bill Date`, `Issue Date`, `Date`
- **Optional fields**: `consumer_number`, `amount_payable`

## 5. IT Return (`it_return.default`)

- **Anchors** (2 groups):
  1. `income tax return`, `acknowledgement`, `itr-v`, `indian income tax return verification form`
  2. `assessment year`, `pan`, `gross total income`, `total income`, `taxes paid`
- **Required fields**:
  - `assessee_name`: `Name`, `Assessee`, `Name of Taxpayer`
  - `pan`: `PAN`, `Permanent Account Number`
  - `assessment_year`: `Assessment Year`, `AY`
  - `gross_total_income`: `Gross Total Income`, `Total Gross Income`
  - `total_income`: `Total Income`, `Taxable Income`
- **Optional fields**: `total_deductions`
- **Rules**:
  - `PAN_SYNTAX_VALID` (blocking): matches Indian 10-character PAN format.

## 6. Other (`id_employee.default` / `other.default`)

Selecting `Other` (`docType: 6`) resolves to one of two templates:

- **`id_employee.default`** (chosen when both anchor groups match):
  - **Anchors**: (`employee id card`, `identity card`, `employee identification card`, `sample employee id card`) and (`employee information`, `organization`, `full name`, `employee id`, `valid until`).
  - **Required fields**: `full_name`, `organization`, `employee_id`.
  - **Optional fields**: `designation`, `department`, `date_of_joining`, `valid_until`, `work_location`, `email`.
  - **Rules**: `ID_NOT_EXPIRED` (blocking if `valid_until` is present).
- **`other.default`** (fallback when employee ID anchors do not match):
  - Accepts any valid PDF/image file with no mandatory fields or blocking content rules.

## Cross-document bundle checks

When verifying multiple documents together via `/v1/verify/bundle`, the service also checks:

- Name consistency (`token_set_ratio >= 80`) across ID card, salary slip, and bank statement.
- PAN consistency whenever a PAN is extracted from two or more documents.
- Salary credit reconciliation between the salary slip `net_pay` and credited transactions in the bank statement.
