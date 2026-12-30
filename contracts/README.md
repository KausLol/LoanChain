# LoanChain Smart Contracts

Deployment guide for Remix IDE on Ethereum Sepolia Testnet (`chainId: 11155111`).

## Compiler settings

- Solidity version: `0.8.19`
- Optimization: enabled, `200` runs

## Deployment order

1. `IssuerRegistry.sol` (no constructor arguments) -> `ISSUER_REGISTRY_ADDRESS`
2. `DocumentRegistry.sol` (`ISSUER_REGISTRY_ADDRESS`) -> `DOC_REGISTRY_ADDRESS`
3. `ConsentManager.sol` (no constructor arguments) -> `CONSENT_MANAGER_ADDRESS`
4. `LoanApplication.sol` (`DOC_REGISTRY_ADDRESS`, `ISSUER_REGISTRY_ADDRESS`) -> `LOAN_APPLICATION_ADDRESS`
5. `AIAttestation.sol` (`DOC_REGISTRY_ADDRESS`, `AI_SIGNER_ADDRESS`) -> `AI_ATTESTATION_ADDRESS`
   - `AI_SIGNER_ADDRESS` is the public address corresponding to `AI_SIGNER_PRIVATE_KEY` in `ai-service/.env`.

## Post-deployment configuration

1. Register trusted document issuers via `IssuerRegistry.addIssuer(address, name, type)`.
2. Register loan officers via `LoanApplication.addOfficer(address)`.
3. Link `AIAttestation` on `LoanApplication` by calling `LoanApplication.setAIAttestation(AI_ATTESTATION_ADDRESS)`.
4. Optional: call `LoanApplication.setRequireAIForDocsVerified(true)` to block `markDocsVerified` unless every attached document has a non-rejected on-chain AI attestation.

## Frontend environment variables

Add the deployed addresses to `frontend/.env`:

```env
VITE_ISSUER_REGISTRY=<deployed address>
VITE_DOC_REGISTRY=<deployed address>
VITE_CONSENT_MANAGER=<deployed address>
VITE_LOAN_APPLICATION=<deployed address>
VITE_AI_ATTESTATION=<deployed address>
VITE_AI_SERVICE_URL=http://localhost:8000
```
