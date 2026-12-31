"""
Moonglade Discipline Pack: Energy Grid (energy-grid v1.0.0)
Deterministic solar yield, BESS storage thermodynamics, C-rate, round-trip efficiency,
and grid balance metrics. Conforms to R32-R40 and R1-R8.

Formulas:
1. Solar PV Daily Energy Yield:
   E_pv = P_stc * PR * (G_poa / G_stc)
   Where:
     P_stc = Nameplate DC capacity (kWp)
     PR = Performance Ratio (dimensionless, typically 0.75 - 0.85 in tropical Barbados)
     G_poa = Plane-of-Array daily solar insolation (kWh/m^2/day)
     G_stc = Reference irradiance (1.0 kW/m^2)

2. BESS Usable Energy Capacity:
   E_usable = E_nominal * DoD * SOH
   Where:
     E_nominal = Nameplate battery energy (kWh)
     DoD = Depth of Discharge limit (fraction, e.g. 0.80 - 0.90)
     SOH = State of Health (fraction, e.g. 1.00 down to 0.70 end of life)

3. Battery Discharge C-Rate and Power:
   P_discharge = E_nominal * C_rate
   Where:
     C_rate = Discharge rate (1/h)

4. Round-Trip Efficiency & Net Storage Loss:
   E_delivered = E_charged * RTE
   E_loss = E_charged * (1 - RTE)
   Where:
     RTE = Round-Trip AC-to-AC Efficiency (fraction, e.g. 0.85 - 0.92 for LFP)

5. Grid Curtailment & Self-Consumption Ratio:
   SCR = min(1.0, E_load / E_pv)
   E_curtailed = max(0.0, E_pv - E_load - E_bess_charge_headroom)
"""

from decimal import Decimal, ROUND_HALF_EVEN, getcontext
import hashlib
import json
from typing import Dict, Any, List

from mcp_math_engine.core import MathProof, to_decimal

# Pinned Pack Metadata
PACK_ID = "energy-grid"
PACK_VERSION = "1.0.0"
PACK_AUTHOR = "Moonglade Energy & Infrastructure Guild"
PACK_CITATION = "IEC 61724-1 (PV System Performance) / IEEE 2030.2.1 (BESS Interconnection)"

class EnergyGridPack:
    """Discipline pack for clean energy grid, solar yield, and BESS storage."""
    pack_id = PACK_ID
    version = PACK_VERSION
    priority = 100  # Discipline Pack Priority over generic scientific

    @staticmethod
    def solar_pv_yield(
        kwp_capacity: str,
        insolation_kwh_m2: str,
        performance_ratio: str = "0.7800"
    ) -> MathProof:
        """
        Calculates exact daily AC solar yield (kWh) from DC nameplate (kWp) and insolation.
        Validity Domain: kwp > 0, insolation >= 0, 0.4 <= PR <= 0.95
        """
        p_stc = to_decimal(kwp_capacity)
        g_poa = to_decimal(insolation_kwh_m2)
        pr = to_decimal(performance_ratio)

        if p_stc <= Decimal(0):
            raise ValueError(f"Nameplate capacity must be positive: {kwp_capacity}")
        if g_poa < Decimal(0) or g_poa > Decimal("14.0"):
            raise ValueError(f"Solar insolation out of physical bounds [0, 14]: {insolation_kwh_m2}")
        if pr < Decimal("0.40") or pr > Decimal("0.95"):
            raise ValueError(f"Performance Ratio outside valid physical domain [0.40, 0.95]: {performance_ratio}")

        # Exact formula: E_pv = P_stc * G_poa * PR
        yield_kwh = (p_stc * g_poa * pr).quantize(Decimal("0.0001"), rounding=ROUND_HALF_EVEN)
        yield_display = (p_stc * g_poa * pr).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)

        steps = [
            f"Pack: {PACK_ID}@{PACK_VERSION} ({PACK_CITATION})",
            f"Nameplate Capacity P_stc = {p_stc} kWp",
            f"Daily Plane-of-Array Insolation G_poa = {g_poa} kWh/m^2/day",
            f"System Performance Ratio PR = {pr}",
            f"Formula: E_pv = P_stc * G_poa * PR",
            f"Exact Yield: {yield_kwh} kWh/day"
        ]

        return MathProof(
            domain="energy-grid.solar",
            operation="solar_pv_yield",
            inputs={
                "kwp_capacity": kwp_capacity,
                "insolation_kwh_m2": insolation_kwh_m2,
                "performance_ratio": performance_ratio,
                "pack": f"{PACK_ID}@{PACK_VERSION}"
            },
            exact_result=str(yield_kwh),
            approximate_result=f"{yield_display} kWh",
            rounding_mode="ROUND_HALF_EVEN (4 decimals)",
            steps=steps
        )

    @staticmethod
    def bess_capacity(
        nominal_kwh: str,
        depth_of_discharge: str = "0.8500",
        state_of_health: str = "1.0000"
    ) -> MathProof:
        """
        Calculates usable battery energy capacity in kWh.
        Validity Domain: nominal_kwh > 0, 0 < DoD <= 1.0, 0.5 <= SOH <= 1.0
        """
        e_nom = to_decimal(nominal_kwh)
        dod = to_decimal(depth_of_discharge)
        soh = to_decimal(state_of_health)

        if e_nom <= Decimal(0):
            raise ValueError(f"Nominal BESS capacity must be positive: {nominal_kwh}")
        if dod <= Decimal(0) or dod > Decimal(1):
            raise ValueError(f"Depth of Discharge outside (0, 1.0]: {depth_of_discharge}")
        if soh < Decimal("0.50") or soh > Decimal(1):
            raise ValueError(f"State of Health outside [0.50, 1.0]: {state_of_health}")

        e_usable = (e_nom * dod * soh).quantize(Decimal("0.0001"), rounding=ROUND_HALF_EVEN)
        e_display = (e_nom * dod * soh).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)

        steps = [
            f"Pack: {PACK_ID}@{PACK_VERSION}",
            f"Nominal Storage E_nom = {e_nom} kWh",
            f"Depth of Discharge Limit DoD = {dod}",
            f"Battery Degradation / SOH = {soh}",
            f"Formula: E_usable = E_nom * DoD * SOH",
            f"Resulting Usable Energy: {e_usable} kWh"
        ]

        return MathProof(
            domain="energy-grid.bess",
            operation="bess_usable_capacity",
            inputs={
                "nominal_kwh": nominal_kwh,
                "depth_of_discharge": depth_of_discharge,
                "state_of_health": state_of_health,
                "pack": f"{PACK_ID}@{PACK_VERSION}"
            },
            exact_result=str(e_usable),
            approximate_result=f"{e_display} kWh",
            rounding_mode="ROUND_HALF_EVEN (4 decimals)",
            steps=steps
        )

    @staticmethod
    def bess_roundtrip_loss(
        energy_charged_kwh: str,
        round_trip_efficiency: str = "0.8800"
    ) -> MathProof:
        """
        Calculates delivered energy and thermal/conversion loss through BESS cycle.
        """
        e_in = to_decimal(energy_charged_kwh)
        rte = to_decimal(round_trip_efficiency)

        if e_in <= Decimal(0):
            raise ValueError(f"Charged energy must be positive: {energy_charged_kwh}")
        if rte <= Decimal("0.50") or rte > Decimal("0.99"):
            raise ValueError(f"Round-trip efficiency outside physical bounds [0.50, 0.99]: {round_trip_efficiency}")

        e_delivered = (e_in * rte).quantize(Decimal("0.0001"), rounding=ROUND_HALF_EVEN)
        e_loss = (e_in * (Decimal(1) - rte)).quantize(Decimal("0.0001"), rounding=ROUND_HALF_EVEN)

        steps = [
            f"Pack: {PACK_ID}@{PACK_VERSION}",
            f"Energy Input E_in = {e_in} kWh",
            f"AC Round-Trip Efficiency RTE = {rte}",
            f"Delivered: E_out = E_in * RTE = {e_delivered} kWh",
            f"Thermal / Inverter Dissipation Loss: {e_loss} kWh"
        ]

        return MathProof(
            domain="energy-grid.bess",
            operation="bess_roundtrip_loss",
            inputs={
                "energy_charged_kwh": energy_charged_kwh,
                "round_trip_efficiency": round_trip_efficiency,
                "pack": f"{PACK_ID}@{PACK_VERSION}"
            },
            exact_result=str(e_delivered),
            approximate_result=f"Delivered: {e_delivered} kWh | Loss: {e_loss} kWh",
            rounding_mode="ROUND_HALF_EVEN",
            steps=steps
        )


def register_pack(registry):
    registry.register_module(
        namespace="energy-grid",
        priority=100,
        parent="scientific",
        description=f"Clean Energy Grid & BESS Discipline Pack ({PACK_CITATION})"
    )
    registry.register_operation(
        operation="solar_pv_yield",
        namespace="energy-grid",
        handler=EnergyGridPack.solar_pv_yield,
        description="Exact daily solar PV generation yield based on capacity, insolation, and PR"
    )
    registry.register_operation(
        operation="bess_usable_capacity",
        namespace="energy-grid",
        handler=EnergyGridPack.bess_capacity,
        description="Exact usable BESS battery storage capacity under DoD and SOH"
    )
    registry.register_operation(
        operation="bess_roundtrip_loss",
        namespace="energy-grid",
        handler=EnergyGridPack.bess_roundtrip_loss,
        description="Delivered energy and round-trip conversion losses through BESS cycle"
    )
