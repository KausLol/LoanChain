# LoanChain

![Solidity](https://ziadoua.github.io/m3-Markdown-Badges/badges/Solidity/solidity2.svg)
![React](https://ziadoua.github.io/m3-Markdown-Badges/badges/React/react2.svg)
![Python](https://ziadoua.github.io/m3-Markdown-Badges/badges/Python/python2.svg)
![FastAPI](https://ziadoua.github.io/m3-Markdown-Badges/badges/FastAPI/fastapi2.svg)
[![License: MIT](https://ziadoua.github.io/m3-Markdown-Badges/badges/LicenceMIT/licencemit2.svg)](LICENSE)


![Title Card](titlecard.png)

LoanChain is a loan application and document verification dApp on Ethereum Sepolia. Applicants hash documents locally in the browser, pin encrypted or raw files to IPFS via Pinata, anchor hashes on-chain, and optionally run automated verification before submitting a loan request. Loan officers review the on-chain attestations, affordability estimates, and IPFS files to approve, counter-offer, or reject applications.

## Repository layout

- `contracts/` - Solidity contracts (`IssuerRegistry`, `DocumentRegistry`, `ConsentManager`, `LoanApplication`, `AIAttestation`) targeting Solidity `0.8.19` on Sepolia.
- `ai-service/` - FastAPI backend that extracts PDF/image text with PyMuPDF (with optional Tesseract OCR fallback), checks YAML rule templates, runs PDF forensics and a `pgmpy` Bayesian risk model, estimates loan affordability/DTI, and signs EIP-712 attestations.
- `frontend/` - React + Vite client using `ethers` v6 and MetaMask.
- [TEMPLATES.md](TEMPLATES.md) - Supported document templates, expected labels, and validation rules.

## Prerequisites

- MetaMask connected to Ethereum Sepolia testnet
- Python 3.11+
- Node.js 18+
- Optional: Pinata JWT or API key/secret for IPFS pinning (without Pinata credentials, uploads fall back to simulated IPFS URIs in the UI)

## Setup

### 1. Deploy contracts

Follow [contracts/README.md](contracts/README.md) to deploy the five contracts in order via Remix IDE (`0.8.19`, optimizer enabled with 200 runs), then link `AIAttestation` to `LoanApplication`.

### 2. Run the AI verification service

```bash
cd ai-service
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
```

Generate a development signer keypair and populate `AI_SIGNER_PRIVATE_KEY` in `ai-service/.env`:

```bash
python tools/gen_dev_signer.py
```

Fill in your Sepolia RPC URL and deployed contract addresses in `ai-service/.env`, then start the API:

```bash
uvicorn app.main:app --port 8000 --reload
```

Run tests with:

```bash
pytest
```

### 3. Run the frontend

```bash
cd frontend
npm install
cp .env.example .env
```

Add the deployed contract addresses (and optional Pinata credentials) to `frontend/.env`, then start the dev server:

```bash
npm run dev
```

The app runs at `http://localhost:5173`.

## License

[MIT](LICENSE)
