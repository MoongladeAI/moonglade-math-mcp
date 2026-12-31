"""
Moonglade Deterministic Math Protocol - Retail Banking & Mortgage Adjudication Plugin
Namespace: "financial.banking.adjudication"
Priority: 120 (Parent: "financial")

Wraps BankingMathEngine (GDSR, TDSR, LTV, +200bps stress test, EpochPolicy covenants)
into the unified MathRegistry hierarchy while preserving full ComputationProof metadata.
"""

from decimal import Decimal
import json
from typing import Union
from mcp_math_engine.core import MathProof
from mcp_math_engine.registry import MathRegistry
from .engine import BankingMathEngine


class BankingAdjudicationPack:
    namespace = "financial.banking.adjudication"
    priority = 120

    @staticmethod
    def adjudicate_retail_mortgage(
        gross_monthly_income_bbd: Union[str, int, float, Decimal],
        requested_loan_bbd: Union[str, int, float, Decimal],
        nominal_annual_rate: Union[str, int, float, Decimal],
        tenor_months: int,
        property_value_bbd: Union[str, int, float, Decimal],
        monthly_taxes_insurance_bbd: Union[str, int, float, Decimal] = "0.00",
        existing_monthly_debt_bbd: Union[str, int, float, Decimal] = "0.00",
        policy_id: str = "caribank-retail-credit-standard",
        epoch: str = "2026-Q4",
    ) -> MathProof:
        engine = BankingMathEngine(policy_id=policy_id, epoch=epoch)
        comp_proof = engine.adjudicate_retail_mortgage(
            gross_monthly_income_bbd=Decimal(str(gross_monthly_income_bbd)),
            requested_loan_bbd=Decimal(str(requested_loan_bbd)),
            nominal_annual_rate=Decimal(str(nominal_annual_rate)),
            tenor_months=int(tenor_months),
            property_value_bbd=Decimal(str(property_value_bbd)),
            monthly_taxes_insurance_bbd=Decimal(str(monthly_taxes_insurance_bbd)),
            existing_monthly_debt_bbd=Decimal(str(existing_monthly_debt_bbd)),
        )
        canonical = comp_proof.to_canonical_dict()
        steps = [
            f"Policy: {policy_id} ({epoch}) [Spec Hash: {comp_proof.policy.spec_hash[:16]}...]",
            f"Base EMI: {comp_proof.outputs['monthly_installment_bbd']} BBD | Stressed EMI: {comp_proof.outputs['stressed_monthly_installment_bbd']} BBD",
            f"Ratios -> GDSR: {comp_proof.outputs['gdsr']}, TDSR: {comp_proof.outputs['tdsr']}, LTV: {comp_proof.outputs['ltv']}, Stressed TDSR: {comp_proof.outputs['stressed_tdsr']}",
            f"Verdict: {comp_proof.verdict} (Proof Digest: {comp_proof.proof_digest[:16]}...)",
        ]
        return MathProof(
            domain=BankingAdjudicationPack.namespace,
            operation="adjudicate_retail_mortgage",
            inputs=comp_proof.inputs,
            exact_result=json.dumps(canonical, sort_keys=True),
            approximate_result=f"{comp_proof.verdict} (EMI: {comp_proof.outputs['monthly_installment_bbd']} BBD)",
            rounding_mode="ROUND_HALF_EVEN",
            steps=steps,
            proof_hash=comp_proof.proof_digest,
        )


def register_pack(registry: MathRegistry):
    pack = BankingAdjudicationPack()
    registry.register_module(
        namespace=pack.namespace,
        priority=pack.priority,
        parent="financial",
        description="Epoch-governed retail mortgage underwriting & covenant adjudication (GDSR/TDSR/LTV/+200bps stress)",
    )
    registry.register_operation(
        operation="adjudicate_retail_mortgage",
        namespace=pack.namespace,
        handler=pack.adjudicate_retail_mortgage,
        description="Full deterministic retail mortgage underwriting with epoch policy covenants",
    )
