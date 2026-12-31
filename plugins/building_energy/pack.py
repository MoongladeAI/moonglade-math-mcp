"""
Moonglade Deterministic Math Protocol - Building Energy Domain Pack
Namespace: "building.energy"
Priority: 50

Covers:
- Municipal Energy Consumption Growth & GWh Deltas
- Sector Share Comparisons (Residential vs Total)
- Architectural BIM Space Rates & Resurfacing Budget Sufficiency (€/m²)
- Energy Intensity & Emission Baselines
"""

from decimal import Decimal, ROUND_HALF_EVEN, getcontext
import json
from typing import Dict, Any, List, Optional, Tuple, Union

from mcp_math_engine.core import MathProof, fixed, to_decimal
from mcp_math_engine.registry import MathRegistry

getcontext().prec = 35
getcontext().rounding = ROUND_HALF_EVEN

class BuildingEnergyPack:
    """Specialized mathematical pack for municipal energy, building benchmarks, and BIM budget rates."""
    namespace = "building.energy"
    priority = 50

    @staticmethod
    def consumption_growth(val_2023: Union[int, float, str], val_2024: Union[int, float, str], decimals: int = 2) -> MathProof:
        v1 = to_decimal(val_2023)
        v2 = to_decimal(val_2024)
        abs_growth = v2 - v1
        pct_growth = (abs_growth / v1) * Decimal("100")
        approx_abs = fixed(abs_growth, decimals)
        approx_pct = fixed(pct_growth, decimals)

        steps = [
            f"2023 Consumption: {v1} GWh",
            f"2024 Consumption: {v2} GWh",
            f"Absolute Growth: {abs_growth} GWh",
            f"Percentage Growth: {pct_growth}%",
            f"Rounded: +{approx_abs} GWh (+{approx_pct}%)"
        ]

        result_dict = {
            "absolute_growth_gwh": f"{approx_abs}",
            "percentage_growth": f"{approx_pct}%"
        }

        return MathProof(
            domain="building.energy",
            operation="consumption_growth",
            inputs={"val_2023": str(val_2023), "val_2024": str(val_2024), "decimals": decimals},
            exact_result=json.dumps(result_dict),
            approximate_result=f"+{approx_abs} GWh ({approx_pct}%)",
            steps=steps
        )

    @staticmethod
    def sector_share_comparison(city_a_res: Union[int, float, str], city_a_tot: Union[int, float, str],
                                city_b_res: Union[int, float, str], city_b_tot: Union[int, float, str],
                                city_a_name: str = "Helsinki", city_b_name: str = "Espoo",
                                decimals: int = 2) -> MathProof:
        a_r, a_t = to_decimal(city_a_res), to_decimal(city_a_tot)
        b_r, b_t = to_decimal(city_b_res), to_decimal(city_b_tot)

        share_a = (a_r / a_t) * Decimal("100")
        share_b = (b_r / b_t) * Decimal("100")

        diff = abs(share_a - share_b)
        higher_city = city_a_name if share_a > share_b else city_b_name

        steps = [
            f"{city_a_name}: {a_r} / {a_t} GWh = {share_a:.{decimals}f}%",
            f"{city_b_name}: {b_r} / {b_t} GWh = {share_b:.{decimals}f}%",
            f"Difference: {diff:.{decimals}f} percentage points",
            f"Higher Share City: {higher_city}"
        ]

        result_dict = {
            f"{city_a_name}_share": f"{fixed(share_a, decimals)}%",
            f"{city_b_name}_share": f"{fixed(share_b, decimals)}%",
            "higher_city": higher_city,
            "percentage_point_difference": f"{fixed(diff, decimals)}"
        }

        return MathProof(
            domain="building.energy",
            operation="sector_share_comparison",
            inputs={
                "city_a": city_a_name, "city_a_res": str(city_a_res), "city_a_tot": str(city_a_tot),
                "city_b": city_b_name, "city_b_res": str(city_b_res), "city_b_tot": str(city_b_tot),
                "decimals": decimals
            },
            exact_result=json.dumps(result_dict),
            approximate_result=f"{higher_city} higher by {fixed(diff, decimals)} pp",
            steps=steps
        )

    @staticmethod
    def bim_space_cost(area_sqm: Union[int, float, str], rate_per_sqm: Union[int, float, str], budget: Union[int, float, str], decimals: int = 2) -> MathProof:
        a = to_decimal(area_sqm)
        r = to_decimal(rate_per_sqm)
        b = to_decimal(budget)

        total_cost = a * r
        is_sufficient = total_cost <= b
        remaining = b - total_cost

        steps = [
            f"Area: {a} m²",
            f"Rate: €{r} per m²",
            f"Total Cost: {a} * {r} = €{total_cost:.{decimals}f}",
            f"Budget: €{b}",
            f"Budget Sufficient: {is_sufficient} (Remaining/Deficit: €{remaining:.{decimals}f})"
        ]

        result_dict = {
            "total_charge": f"€{fixed(total_cost, decimals)}",
            "budget_sufficient": is_sufficient,
            "variance": f"€{fixed(remaining, decimals)}"
        }

        return MathProof(
            domain="building.energy",
            operation="bim_space_cost",
            inputs={"area_sqm": str(area_sqm), "rate": str(rate_per_sqm), "budget": str(budget), "decimals": decimals},
            exact_result=json.dumps(result_dict),
            approximate_result=f"Charge: €{fixed(total_cost, decimals)}, Sufficient: {is_sufficient}",
            steps=steps
        )

def register_pack(registry: MathRegistry):
    pack = BuildingEnergyPack()
    registry.register_module(pack.namespace, pack.priority, parent="basic", description="Municipal building energy benchmarks and BIM rates")
    registry.register_operation("consumption_growth", pack.namespace, pack.consumption_growth)
    registry.register_operation("sector_share_comparison", pack.namespace, pack.sector_share_comparison)
    registry.register_operation("bim_space_cost", pack.namespace, pack.bim_space_cost)
