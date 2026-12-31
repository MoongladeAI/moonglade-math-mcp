"""
Moonglade Financial Math - Epoch Policy Registry
Defines immutable, epoch-versioned constants for banking credit adjudication.
"""

from decimal import Decimal
import hashlib
import json
from typing import Dict, Any

class EpochPolicy:
    """
    An immutable policy definition containing statutory, central bank,
    and institutional credit parameters for a specific epoch.
    """
    def __init__(
        self,
        policy_id: str,
        epoch: str,
        effective_date: str,
        jurisdiction: str,
        institution: str,
        constants: Dict[str, str],
        formulas_spec: Dict[str, str]
    ):
        self.policy_id = policy_id
        self.epoch = epoch
        self.effective_date = effective_date
        self.jurisdiction = jurisdiction
        self.institution = institution
        self.constants = {k: Decimal(str(v)) if self._is_num(v) else v for k, v in constants.items()}
        self._raw_constants = constants
        self.formulas_spec = formulas_spec
        self.spec_hash = self._compute_spec_hash()

    def _is_num(self, val: Any) -> bool:
        try:
            Decimal(str(val))
            return True
        except Exception:
            return False

    def _compute_spec_hash(self) -> str:
        """Computes deterministic SHA-256 digest of policy specification."""
        payload = {
            "policy_id": self.policy_id,
            "epoch": self.epoch,
            "effective_date": self.effective_date,
            "jurisdiction": self.jurisdiction,
            "institution": self.institution,
            "constants": self._raw_constants,
            "formulas_spec": self.formulas_spec
        }
        canonical_str = json.dumps(payload, sort_keys=True, separators=(',', ':'))
        return hashlib.sha256(canonical_str.encode('utf-8')).hexdigest()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "policy_id": self.policy_id,
            "epoch": self.epoch,
            "effective_date": self.effective_date,
            "jurisdiction": self.jurisdiction,
            "institution": self.institution,
            "spec_hash": self.spec_hash,
            "constants": self._raw_constants,
            "formulas_spec": self.formulas_spec
        }


# Canonical Barbados Banking Epochs
REGISTRY: Dict[str, EpochPolicy] = {}

def register_epoch(policy: EpochPolicy):
    REGISTRY[f"{policy.policy_id}@{policy.epoch}"] = policy

# Epoch: Barbados Retail Mortgages Q4 2026 (CariBank demonstration policy; illustrative constants)
BARBADOS_RETAIL_2026_Q4 = EpochPolicy(
    policy_id="caribank-retail-credit-standard",
    epoch="2026-Q4",
    effective_date="2026-10-01",
    jurisdiction="Barbados (BBD)",
    institution="CariBank / Demo Retail Policy",
    constants={
        "MAX_GDSR": "0.3300",          # 33% Gross Debt Service Ratio ceiling
        "MAX_TDSR": "0.4400",          # 44% Total Debt Service Ratio ceiling
        "MAX_LTV": "0.8000",           # 80% Loan-to-Value max without indemnity
        "STRESS_BUFFER_BPS": "200",    # +200 bps interest rate shock requirement
        "STRESSED_MAX_TDSR": "0.4750", # 47.5% Hard ceiling under stressed rates
        "DAY_COUNT_BASIS": "30/360",   # Regional standard mortgage compounding
        "ROUNDING_MODE": "ROUND_HALF_EVEN",
        "DECIMAL_PRECISION": "28"
    },
    formulas_spec={
        "gdsr": "total_housing_costs / gross_monthly_income",
        "tdsr": "total_monthly_obligations / gross_monthly_income",
        "ltv": "loan_principal / appraised_value",
        "emi": "L * (r * (1 + r)^n) / ((1 + r)^n - 1)",
        "rate_stress": "nominal_rate + (stress_buffer_bps / 10000)"
    }
)

# Epoch: Barbados Commercial SME / Hospitality Debt Coverage 2026
BARBADOS_COMMERCIAL_2026 = EpochPolicy(
    policy_id="caribank-commercial-sme-standard",
    epoch="2026-Q4",
    effective_date="2026-10-01",
    jurisdiction="Barbados (BBD)",
    institution="CariBank / Demo Corporate Policy",
    constants={
        "MIN_DSCR": "1.2000",          # 1.20x Net Operating Income / Debt Service
        "MIN_ICR": "2.5000",           # 2.5x EBITDA / Annual Interest
        "MAX_LEVERAGE_DEBT_EBITDA": "3.5000",
        "TOURISM_HAIRCUT_PCT": "0.1900", # 19% revenue haircut stress test
        "STRESS_BUFFER_BPS": "275",    # +275 bps prime floating rate hike
        "ROUNDING_MODE": "ROUND_HALF_EVEN"
    },
    formulas_spec={
        "dscr": "net_operating_income / total_annual_debt_service",
        "icr": "ebitda / annual_interest_expense",
        "leverage": "total_debt / ebitda"
    }
)

register_epoch(BARBADOS_RETAIL_2026_Q4)
register_epoch(BARBADOS_COMMERCIAL_2026)

def get_policy(policy_id: str, epoch: str) -> EpochPolicy:
    key = f"{policy_id}@{epoch}"
    if key not in REGISTRY:
        raise ValueError(f"Epoch policy '{key}' not registered.")
    return REGISTRY[key]
