"""
Moonglade Financial Math - Deterministic Computation Engine
Zero floating-point rounding errors. Banker's rounding (ROUND_HALF_EVEN).
Produces canonical proof vectors for cryptographic sealing.
"""

from decimal import Decimal, ROUND_HALF_EVEN, getcontext
import hashlib
import json
from typing import Dict, Any, List
from .epoch_policy import EpochPolicy, get_policy

# Set high fixed-point precision
getcontext().prec = 28
getcontext().rounding = ROUND_HALF_EVEN

def _d(val: Any) -> Decimal:
    """Helper to convert to exact Decimal."""
    return Decimal(str(val))

def _round_cents(val: Decimal) -> Decimal:
    """Rounds to 2 decimal places using Banker's Rounding (ROUND_HALF_EVEN)."""
    return val.quantize(Decimal('0.01'), rounding=ROUND_HALF_EVEN)

def _round_ratio(val: Decimal) -> Decimal:
    """Rounds ratios to 4 decimal places."""
    return val.quantize(Decimal('0.0001'), rounding=ROUND_HALF_EVEN)

class ComputationProof:
    """
    Encapsulates a deterministic calculation with its inputs, outputs,
    active epoch policy, and SHA-256 proof digests.
    """
    def __init__(
        self,
        computation_type: str,
        policy: EpochPolicy,
        inputs: Dict[str, Any],
        outputs: Dict[str, Any],
        verdict: str,
        covenants_evaluated: List[Dict[str, Any]]
    ):
        self.computation_type = computation_type
        self.policy = policy
        self.inputs = inputs
        self.outputs = outputs
        self.verdict = verdict
        self.covenants_evaluated = covenants_evaluated

        # Deterministic hashing
        self.input_hash = self._hash_dict(inputs)
        self.output_hash = self._hash_dict(outputs)
        self.proof_digest = self._compute_proof_digest()

    def _hash_dict(self, d: Dict[str, Any]) -> str:
        s = json.dumps(d, sort_keys=True, separators=(',', ':'))
        return hashlib.sha256(s.encode('utf-8')).hexdigest()

    def _compute_proof_digest(self) -> str:
        composite = (
            f"POLICY:{self.policy.spec_hash}|"
            f"TYPE:{self.computation_type}|"
            f"IN:{self.input_hash}|"
            f"OUT:{self.output_hash}|"
            f"VERDICT:{self.verdict}"
        )
        return hashlib.sha256(composite.encode('utf-8')).hexdigest()

    def to_canonical_dict(self) -> Dict[str, Any]:
        return {
            "$schema": "https://moonglade.ai/schemas/computation-proof-v1.json",
            "computation_type": self.computation_type,
            "policy": self.policy.to_dict(),
            "inputs": self.inputs,
            "outputs": self.outputs,
            "verdict": self.verdict,
            "covenants_evaluated": self.covenants_evaluated,
            "integrity": {
                "policy_spec_hash": self.policy.spec_hash,
                "input_hash": self.input_hash,
                "output_hash": self.output_hash,
                "proof_digest": self.proof_digest
            }
        }


class BankingMathEngine:
    """
    Deterministic textbook financial math engine for commercial and retail banking.
    """
    def __init__(self, policy_id: str = "caribank-retail-credit-standard", epoch: str = "2026-Q4"):
        self.policy = get_policy(policy_id, epoch)

    def calculate_equated_monthly_installment(self, principal: Decimal, annual_rate: Decimal, tenor_months: int) -> Decimal:
        """
        Exact textbook annuity payment formula:
        EMI = L * [r * (1 + r)^n] / [(1 + r)^n - 1]
        """
        monthly_rate = annual_rate / _d(12)
        if monthly_rate == Decimal(0):
            return _round_cents(principal / _d(tenor_months))

        compound_factor = (_d(1) + monthly_rate) ** tenor_months
        emi = principal * (monthly_rate * compound_factor) / (compound_factor - _d(1))
        return _round_cents(emi)

    def adjudicate_retail_mortgage(
        self,
        gross_monthly_income_bbd: Decimal,
        requested_loan_bbd: Decimal,
        nominal_annual_rate: Decimal,
        tenor_months: int,
        property_value_bbd: Decimal,
        monthly_taxes_insurance_bbd: Decimal = Decimal("0.00"),
        existing_monthly_debt_bbd: Decimal = Decimal("0.00")
    ) -> ComputationProof:
        """
        Full deterministic retail mortgage underwriting with GDSR, TDSR, LTV,
        and rate shock stress testing as set by the active policy.
        """
        if requested_loan_bbd <= Decimal(0):
            raise ValueError("requested_loan_bbd must be > 0")
        if property_value_bbd <= Decimal(0):
            raise ValueError("property_value_bbd must be > 0")
        if tenor_months <= 0:
            raise ValueError("tenor_months must be > 0")
        if gross_monthly_income_bbd <= Decimal(0):
            raise ValueError("gross_monthly_income_bbd must be > 0")
        if nominal_annual_rate < Decimal(0) or monthly_taxes_insurance_bbd < Decimal(0) or existing_monthly_debt_bbd < Decimal(0):
            raise ValueError("rates, taxes, and existing debt must be >= 0")

        # 1. Base Loan Calculations
        base_emi = self.calculate_equated_monthly_installment(requested_loan_bbd, nominal_annual_rate, tenor_months)
        total_repaid = base_emi * _d(tenor_months)
        total_interest = total_repaid - requested_loan_bbd

        # 2. Base Affordability Ratios
        total_housing_costs = base_emi + monthly_taxes_insurance_bbd
        total_monthly_debt = total_housing_costs + existing_monthly_debt_bbd

        gdsr = _round_ratio(total_housing_costs / gross_monthly_income_bbd)
        tdsr = _round_ratio(total_monthly_debt / gross_monthly_income_bbd)
        ltv = _round_ratio(requested_loan_bbd / property_value_bbd)

        # 3. Macro Stress Test (+200 bps shock)
        stress_bps = _d(self.policy.constants["STRESS_BUFFER_BPS"])
        stressed_rate = nominal_annual_rate + (stress_bps / _d(10000))
        stressed_emi = self.calculate_equated_monthly_installment(requested_loan_bbd, stressed_rate, tenor_months)
        stressed_debt = stressed_emi + monthly_taxes_insurance_bbd + existing_monthly_debt_bbd
        stressed_tdsr = _round_ratio(stressed_debt / gross_monthly_income_bbd)

        # 4. Covenant Checks
        max_gdsr = self.policy.constants["MAX_GDSR"]
        max_tdsr = self.policy.constants["MAX_TDSR"]
        max_ltv = self.policy.constants["MAX_LTV"]
        stressed_max_tdsr = self.policy.constants["STRESSED_MAX_TDSR"]

        covenants = [
            {
                "rule": "GDSR_WITHIN_LIMIT",
                "calculated": str(gdsr),
                "threshold": str(max_gdsr),
                "passed": gdsr <= max_gdsr
            },
            {
                "rule": "TDSR_WITHIN_LIMIT",
                "calculated": str(tdsr),
                "threshold": str(max_tdsr),
                "passed": tdsr <= max_tdsr
            },
            {
                "rule": "LTV_WITHIN_LIMIT",
                "calculated": str(ltv),
                "threshold": str(max_ltv),
                "passed": ltv <= max_ltv
            },
            {
                "rule": "STRESSED_TDSR_WITHIN_LIMIT",
                "calculated": str(stressed_tdsr),
                "threshold": str(stressed_max_tdsr),
                "passed": stressed_tdsr <= stressed_max_tdsr
            }
        ]

        all_passed = all(c["passed"] for c in covenants)
        verdict = "APPROVED" if all_passed else "REJECTED_COVENANT_BREACH"

        inputs_record = {
            "gross_monthly_income_bbd": str(_round_cents(gross_monthly_income_bbd)),
            "requested_loan_bbd": str(_round_cents(requested_loan_bbd)),
            "nominal_annual_rate": str(nominal_annual_rate),
            "tenor_months": tenor_months,
            "property_value_bbd": str(_round_cents(property_value_bbd)),
            "monthly_taxes_insurance_bbd": str(_round_cents(monthly_taxes_insurance_bbd)),
            "existing_monthly_debt_bbd": str(_round_cents(existing_monthly_debt_bbd))
        }

        outputs_record = {
            "monthly_installment_bbd": str(base_emi),
            "total_interest_bbd": str(_round_cents(total_interest)),
            "gdsr": str(gdsr),
            "tdsr": str(tdsr),
            "ltv": str(ltv),
            "stressed_annual_rate": str(stressed_rate),
            "stressed_monthly_installment_bbd": str(stressed_emi),
            "stressed_tdsr": str(stressed_tdsr)
        }

        return ComputationProof(
            computation_type="RETAIL_MORTGAGE_ADJUDICATION",
            policy=self.policy,
            inputs=inputs_record,
            outputs=outputs_record,
            verdict=verdict,
            covenants_evaluated=covenants
        )
