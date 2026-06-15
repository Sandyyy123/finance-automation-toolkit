"""Shipping-cost allocation across order lines.

A single freight charge on a multi-line order must be pushed down to each
line so that per-product margin is accurate. Supports three allocation
bases - by extended value, by weight, by quantity - and guarantees the
allocated parts sum exactly to the freight total (no rounding leakage).
"""
from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP


def _money(value) -> Decimal:
    return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def allocate_shipping(lines: list[dict], freight, basis: str = "value") -> list[dict]:
    """Allocate `freight` across `lines` on the chosen basis.

    Each line dict needs: sku, value (extended price), weight, quantity.
    Returns the same lines with a `freight_allocated` key added.
    The largest line absorbs any rounding remainder so the parts reconcile
    exactly to the freight total.
    """
    freight = _money(freight)
    if not lines:
        return []

    key = {"value": "value", "weight": "weight", "quantity": "quantity"}[basis]
    weights = [Decimal(str(line[key])) for line in lines]
    total_weight = sum(weights)

    if total_weight == 0:
        # Degenerate basis -> split evenly.
        weights = [Decimal(1)] * len(lines)
        total_weight = Decimal(len(lines))

    allocated = [_money(freight * w / total_weight) for w in weights]

    # Reconcile rounding drift onto the largest line.
    drift = freight - sum(allocated)
    if drift != 0:
        biggest = max(range(len(lines)), key=lambda i: weights[i])
        allocated[biggest] = _money(allocated[biggest] + drift)

    out = []
    for line, part in zip(lines, allocated):
        enriched = dict(line)
        enriched["freight_allocated"] = part
        out.append(enriched)
    return out
