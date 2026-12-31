"""
Verification test suite for dynamic plugin discovery and execution across all 5 domain plugins.
"""

from mcp_math_engine import engine
from plugins import discover_and_register_plugins


def test_all_five_plugins_discovered_and_registered():
    loaded = discover_and_register_plugins(engine)
    expected = [
        "banking_adjudication",
        "building_energy",
        "energy_grid",
        "municipal_spatial",
        "transit_mobility",
    ]
    for plugin_name in expected:
        assert plugin_name in loaded, f"Missing expected plugin: {plugin_name}"


def test_building_energy_plugin_execution():
    proof = engine.execute("bim_space_cost", area_sqm="120", rate_per_sqm="45.50", budget="6000")
    assert proof.domain == "building.energy"
    assert len(proof.proof_hash) == 64


def test_banking_adjudication_plugin_execution():
    proof = engine.execute(
        "adjudicate_retail_mortgage",
        gross_monthly_income_bbd="12500.00",
        requested_loan_bbd="420000.00",
        nominal_annual_rate="0.0625",
        tenor_months=300,
        property_value_bbd="525000.00",
        monthly_taxes_insurance_bbd="350.00",
        existing_monthly_debt_bbd="450.00",
    )
    assert proof.domain == "financial.banking.adjudication"
    assert "APPROVED" in (proof.approximate_result or "")
    assert len(proof.proof_hash) == 64
