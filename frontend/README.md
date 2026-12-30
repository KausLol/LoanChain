# LoanChain Frontend

React + Vite frontend using `ethers` v6 and MetaMask on Ethereum Sepolia.

## Scripts

```bash
npm install
npm run dev
npm run build
npm run lint
```

## Environment variables

Copy `.env.example` to `.env` and set:

- `VITE_ISSUER_REGISTRY`
- `VITE_DOC_REGISTRY`
- `VITE_CONSENT_MANAGER`
- `VITE_LOAN_APPLICATION`
- `VITE_AI_ATTESTATION`
- `VITE_AI_SERVICE_URL` (defaults to `http://localhost:8000`)
- `VITE_PINATA_JWT` / `VITE_PINATA_API_KEY` / `VITE_PINATA_API_SECRET` / `VITE_PINATA_GATEWAY` (optional; falls back to backend relay or simulated CIDs if unset)
