"""Finance Automation Toolkit - runnable demo.

Demonstrates the three recurring finance jobs this toolkit automates:
  1. Sales-tax computation (nexus + exemption aware)
  2. Shipping-cost allocation across order lines
  3. Reconciliation + data-integrity checks

Run:  python main.py
No third-party dependencies required (uses only the standard library).
"""
from decimal import Decimal

from finauto import (
    LineItem,
    RateRule,
    compute_order_tax,
    allocate_shipping,
    reconcile,
    integrity_report,
)


def demo_sales_tax():
    print("=" * 60)
    print("1. SALES TAX  (Texas, shipping taxable, one exempt SKU)")
    print("=" * 60)
    items = [
        LineItem(sku="WIDGET-A", amount="120.00", quantity=2),
        LineItem(sku="GROCERY-B", amount="40.00", quantity=1, exempt=True),
    ]
    rule = RateRule("TX", Decimal("0.0825"), shipping_taxable=True)
    result = compute_order_tax(items, shipping="15.00", rule=rule)
    for ln in result.lines:
        print(f"  {ln.sku:12} base={ln.taxable_base:>8} "
              f"rate={ln.rate} tax={ln.tax:>6}  [{ln.rule}]")
    print(f"  subtotal={result.subtotal}  shipping={result.shipping}  "
          f"tax={result.tax_total}  GRAND={result.grand_total}\n")


def demo_shipping_allocation():
    print("=" * 60)
    print("2. SHIPPING ALLOCATION  ($30 freight, by value)")
    print("=" * 60)
    lines = [
        {"sku": "A", "value": 240, "weight": 2, "quantity": 2},
        {"sku": "B", "value": 60, "weight": 5, "quantity": 1},
    ]
    allocated = allocate_shipping(lines, freight="30.00", basis="value")
    for line in allocated:
        print(f"  {line['sku']:4} value={line['value']:>5} "
              f"freight_allocated={line['freight_allocated']}")
    total = sum(l["freight_allocated"] for l in allocated)
    print(f"  allocated parts sum exactly to freight: {total}\n")


def demo_reconcile():
    print("=" * 60)
    print("3. RECONCILIATION  (ERP invoice register vs payment processor)")
    print("=" * 60)
    erp = [
        {"invoice": "INV-1001", "amount": 500.00},
        {"invoice": "INV-1002", "amount": 250.00},
        {"invoice": "INV-1003", "amount": 99.00},
    ]
    processor = [
        {"invoice": "INV-1001", "amount": 500.00},
        {"invoice": "INV-1002", "amount": 250.05},   # 5c mismatch
        {"invoice": "INV-1004", "amount": 75.00},     # processor-only
    ]
    rep = reconcile(erp, processor, key="invoice", value="amount")
    print(f"  summary: {rep['summary']}")
    for m in rep["mismatched"]:
        print(f"  MISMATCH {m['invoice']}: erp={m['left']} proc={m['right']} diff={m['diff']}")
    for o in rep["only_left"]:
        print(f"  ERP-only:       {o['invoice']}")
    for o in rep["only_right"]:
        print(f"  Processor-only: {o['invoice']}")

    print("\n  integrity check on ERP register:")
    problems = integrity_report(erp, required=["invoice", "amount"],
                                numeric=["amount"], unique="invoice")
    print("  CLEAN" if not problems else "\n".join("  " + p for p in problems))
    print()


if __name__ == "__main__":
    demo_sales_tax()
    demo_shipping_allocation()
    demo_reconcile()
    print("Done. Each figure above carries the rule/rate that produced it.")
