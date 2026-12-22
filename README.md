# BuildStock — Construction Material Inventory MVP

Project-scoped inventory management for a large construction company, with a FastAPI backend, responsive React web client and dedicated Expo mobile client.

## Scope
- One construction project per deployment; multiple individual project stores.
- Material and supplier masters; purchase orders; GRNs with accepted/rejected quantities.
- Material requisitions, approval and issue.
- Store-to-store transfers with in-transit state.
- Stock balances, append-only movement ledger, adjustments and audit log.
- Dashboard, low-stock alerts and stock/ledger views.
- Role-based API access.

## Quick start

### Backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python -m app.seed
uvicorn app.main:app --reload
```
API docs: http://127.0.0.1:8000/docs

Demo users (all passwords: `ChangeMe123!`):
- admin@buildstock.demo
- manager@buildstock.demo
- storekeeper@buildstock.demo
- engineer@buildstock.demo

### Web
```bash
cd web
npm install
npm run dev
```
Set `VITE_API_URL=http://127.0.0.1:8000` in `web/.env`.

### Mobile
```bash
cd mobile
npm install
npx expo start
```
Set `EXPO_PUBLIC_API_URL` to an API address reachable from the phone. Do not use localhost from a physical device.

## Core rules
- Quantities are stored in each material's base unit.
- Only accepted GRN quantity enters usable stock.
- Issues reduce stock only when posted; negative stock is blocked.
- Transfer dispatch removes stock from source; receipt adds it to destination.
- Posted movements are recorded in a stock ledger; balances are projections.
- Posted documents must be corrected by reversal/adjustment, not deletion.

## Tests
```bash
cd backend
pytest -q
```

## Important
This is a portfolio MVP using fictional demo records. Before production use, replace the development secret, use managed PostgreSQL, HTTPS, backups, MFA, rate limiting, attachment security, monitoring and a formal security review. GST/accounting treatment and approval limits must be configured to the company's policy. Offline sync, barcode, OCR and advanced notifications are not included in this MVP.
