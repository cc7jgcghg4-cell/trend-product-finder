"""Profit calculator for a single product."""

from dataclasses import dataclass


@dataclass
class ProfitResult:
    revenue: float          # money received per sale
    total_cost: float       # all costs per sale
    net_profit: float       # profit per sale
    margin_pct: float       # net profit as % of the selling price
    monthly_profit: float   # net profit x monthly sales
    break_even_ad_cost: float  # max ad spend per sale before you lose money


def calculate_profit(
    selling_price: float,
    supplier_cost: float,
    shipping_cost: float,
    ad_cost_per_sale: float = 0.0,
    platform_fee_pct: float = 0.0,
    monthly_sales: int = 0,
) -> ProfitResult:
    """Calculate profit for one product. All money values are per unit."""
    if selling_price <= 0:
        raise ValueError("Selling price must be greater than 0.")
    if min(supplier_cost, shipping_cost, ad_cost_per_sale, platform_fee_pct, monthly_sales) < 0:
        raise ValueError("Costs, fees and sales cannot be negative.")

    platform_fee = selling_price * platform_fee_pct / 100
    total_cost = supplier_cost + shipping_cost + ad_cost_per_sale + platform_fee
    net_profit = selling_price - total_cost

    return ProfitResult(
        revenue=round(selling_price, 2),
        total_cost=round(total_cost, 2),
        net_profit=round(net_profit, 2),
        margin_pct=round(net_profit / selling_price * 100, 1),
        monthly_profit=round(net_profit * monthly_sales, 2),
        break_even_ad_cost=round(net_profit + ad_cost_per_sale, 2),
    )
