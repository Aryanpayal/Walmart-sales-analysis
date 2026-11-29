def simulate(base_revenue, base_cost, price_change_pct=0, demand_change_pct=0,
             discount_pct=0, cost_change_pct=0):
    # Transparent scenario model: demand elasticity is supplied by the user.
    # Discount reduces realized selling price; demand change adjusts volume.
    adjusted_revenue = base_revenue * (1 + demand_change_pct/100) * (1 + price_change_pct/100)
    adjusted_revenue *= (1 - discount_pct/100)
    adjusted_cost = base_cost * (1 + demand_change_pct/100) * (1 + cost_change_pct/100)
    profit = adjusted_revenue - adjusted_cost
    baseline_profit = base_revenue - base_cost
    return {
        "revenue": adjusted_revenue,
        "cost": adjusted_cost,
        "profit": profit,
        "baseline_profit": baseline_profit,
        "profit_change": profit - baseline_profit,
        "profit_change_pct": ((profit-baseline_profit)/abs(baseline_profit)*100) if baseline_profit else 0
    }
