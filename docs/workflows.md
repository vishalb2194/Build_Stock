# Operational workflows

## Goods receipt
Create PO → record delivery → split delivered quantity into accepted/rejected → post GRN → accepted quantity enters selected store and PO received quantity advances.

## Requisition and issue
Engineer creates requisition → manager approves/rejects → storekeeper issues approved quantity → ledger records outward movement. Insufficient stock blocks issue.

## Store transfer
Create transfer → dispatch posts source outward movement and marks IN_TRANSIT → destination receipt posts inward movement and marks RECEIVED. Receipt before dispatch and duplicate dispatch are blocked.

## Adjustment
Authorized manager enters non-zero quantity delta and reason. Positive delta posts inward; negative delta posts outward subject to available stock. Audit event is written.

## Production hardening
Before live use, add approval separation-of-duties, partial transfer receipts, reversal documents, idempotency keys, PostgreSQL concurrency tests, MFA, rate limiting, secure attachments, backup/restore drills and security review.
