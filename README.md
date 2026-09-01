> **⚠️ Proprietary — All Rights Reserved.** © 2026 Sandeep Grover. This repository is licensed to Sandeep Grover and may **not** be used, run, copied, modified, distributed, or used to train models without prior written permission. Public visibility does not grant a license. See [LICENSE](LICENSE).

---

# Finance Automation Toolkit

A small, auditable Python toolkit for the three recurring jobs that eat the
most manual time in a finance/FP&A function:

1. **Sales tax** - nexus-aware, rate-table driven, handles customer and
   product exemptions and per-state shipping taxability. Every figure carries
   the rate and rule that produced it, so any number reconciles line by line.
2. **Shipping-cost allocation** - pushes a single freight charge down to each
   order line (by value, weight, or quantity) so per-product margin is
   accurate. Allocated parts sum **exactly** to the freight total - no rounding
   leakage.
3. **Reconciliation + data integrity** - joins two systems that should agree
   (ERP vs payment processor, invoice register vs GL), reports matches,
   value mismatches, and one-sided records, and runs integrity assertions that
   catch dirty data before it reaches a report.

Pure standard library - `Decimal` throughout for money-safe arithmetic. No
third-party dependencies needed to run the demo.

## Run

```bash
python main.py
```

## Architecture

```
order data ─┐
            ├─► sales_tax.compute_order_tax ──► line-level tax + audit trail
            ├─► shipping_allocation.allocate_shipping ──► per-line freight
            └─► reconcile.reconcile / integrity_report ──► exceptions report
                                                              │
                                              feeds dashboards (Power BI / Streamlit)
```

The same logic layer is callable from:
- a scheduled **Python** job (cron / Power Automate),
- an **Excel / Power Query** refresh,
- a **Google Apps Script** trigger over Sheets,

so the rules live in one place and every surface gets the same numbers.

## Why it is built this way

- **Decimal, not float** - finance arithmetic must not drift.
- **Audit trail on every figure** - each tax line records the rule that
  produced it, which is what makes reconciliation possible.
- **Exact reconciliation of allocations** - rounding remainder is absorbed
  deterministically so totals always tie out.

---
Built by Dr. Sandeep Grover as a capability sample for finance automation work.
