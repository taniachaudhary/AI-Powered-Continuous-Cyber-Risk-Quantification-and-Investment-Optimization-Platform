from itertools import combinations

def combo_risk_reduction(total_current_risk, combo):
    likelihood_factor = 1.0
    impact_factor = 1.0

    for action in combo:
        likelihood_factor *= (1 - float(action["likelihood_reduction"]))
        impact_factor *= (1 - float(action["impact_reduction"]))

    residual_factor = likelihood_factor * impact_factor
    remaining_risk = total_current_risk * residual_factor
    reduction = total_current_risk - remaining_risk

    return reduction, remaining_risk

def optimise_budget(total_current_risk, mitigations_df, budget):
    options = []

    for _, action in mitigations_df.iterrows():
        options.append({
            "control_id": action["control_id"],
            "action": action["action"],
            "cost": float(action["cost"]),
            "likelihood_reduction": float(action["likelihood_reduction"]),
            "impact_reduction": float(action["impact_reduction"]),
        })

    best = {
        "actions": [],
        "total_cost": 0.0,
        "total_reduction": 0.0,
        "remaining_risk": float(total_current_risk),
        "rosi": 0.0,
    }

    for r in range(1, len(options) + 1):
        for combo in combinations(options, r):
            cost = sum(x["cost"] for x in combo)
            if cost > budget:
                continue

            reduction, remaining = combo_risk_reduction(total_current_risk, combo)

            if reduction > best["total_reduction"]:
                best = {
                    "actions": list(combo),
                    "total_cost": cost,
                    "total_reduction": reduction,
                    "remaining_risk": remaining,
                    "rosi": (((reduction - cost) / cost) * 100 if cost > 0 else 0.0),
                }

    for action in best["actions"]:
        single_reduction, _ = combo_risk_reduction(total_current_risk, [action])
        action["estimated_reduction"] = single_reduction

    return best
