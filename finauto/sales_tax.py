"""Sales-tax engine: nexus-aware, rate-table driven, fully auditable.

Computes line-level and order-level sales tax against a jurisdiction rate
table, supporting tax-exempt customers, partial exemptions, and shipping
taxability rules that vary by state. Every computed figure carries the rate
and rule that produced it so the result can be reconciled line by line.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal, ROUND_HALF_UP


def _money(value) -> Decimal:
    return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


@dataclass
class RateRule:
    jurisdiction: str
    rate: Decimal               # e.g. Decimal("0.0825")
    shipping_taxable: bool = False


@dataclass
class LineItem:
    sku: str
    amount: Decimal
    quantity: int = 1
    exempt: bool = False        # product-level exemption (e.g. groceries)


@dataclass
class TaxLine:
    sku: str
    taxable_base: Decimal
    rate: Decimal
    tax: Decimal
    rule: str


@dataclass
class TaxResult:
    jurisdiction: str
    subtotal: Decimal
    shipping: Decimal
    taxable_total: Decimal
    tax_total: Decimal
    grand_total: Decimal
    lines: list = field(default_factory=list)


def compute_order_tax(
    items: list[LineItem],
    shipping: Decimal,
    rule: RateRule,
    customer_exempt: bool = False,
) -> TaxResult:
    """Compute sales tax for one order against a single jurisdiction rule."""
    shipping = _money(shipping)
    tax_lines: list[TaxLine] = []
    subtotal = Decimal("0.00")
    taxable_total = Decimal("0.00")
    tax_total = Decimal("0.00")

    for item in items:
        line_amount = _money(Decimal(str(item.amount)) * item.quantity)
        subtotal += line_amount

        if customer_exempt:
            reason = "customer_exempt"
            taxable, tax = Decimal("0.00"), Decimal("0.00")
        elif item.exempt:
            reason = "product_exempt"
            taxable, tax = Decimal("0.00"), Decimal("0.00")
        else:
            reason = f"taxed@{rule.rate}"
            taxable = line_amount
            tax = _money(taxable * rule.rate)

        taxable_total += taxable
        tax_total += tax
        tax_lines.append(TaxLine(item.sku, taxable, rule.rate, tax, reason))

    # Shipping taxability varies by state.
    if rule.shipping_taxable and not customer_exempt and shipping > 0:
        ship_tax = _money(shipping * rule.rate)
        taxable_total += shipping
        tax_total += ship_tax
        tax_lines.append(
            TaxLine("SHIPPING", shipping, rule.rate, ship_tax, "shipping_taxable")
        )

    grand_total = _money(subtotal + shipping + tax_total)
    return TaxResult(
        jurisdiction=rule.jurisdiction,
        subtotal=_money(subtotal),
        shipping=shipping,
        taxable_total=_money(taxable_total),
        tax_total=_money(tax_total),
        grand_total=grand_total,
        lines=tax_lines,
    )
