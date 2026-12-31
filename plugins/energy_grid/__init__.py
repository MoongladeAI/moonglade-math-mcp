"""
Manifest & Registration for energy-grid discipline pack.
"""

from .pack import EnergyGridPack, PACK_ID, PACK_VERSION, PACK_CITATION
from mcp_math_engine.registry import engine

def register_energy_grid_pack():
    """Registers energy-grid pack into the hierarchical math registry."""
    engine.register_module(
        namespace="energy-grid",
        priority=100,
        parent="scientific",
        description=f"Clean Energy Grid & BESS Discipline Pack ({PACK_CITATION})"
    )

    engine.register_operation(
        operation="solar_pv_yield",
        namespace="energy-grid",
        handler=EnergyGridPack.solar_pv_yield,
        description="Exact daily solar PV generation yield based on capacity, insolation, and PR"
    )

    engine.register_operation(
        operation="bess_usable_capacity",
        namespace="energy-grid",
        handler=EnergyGridPack.bess_capacity,
        description="Exact usable BESS battery storage capacity under DoD and SOH"
    )

    engine.register_operation(
        operation="bess_roundtrip_loss",
        namespace="energy-grid",
        handler=EnergyGridPack.bess_roundtrip_loss,
        description="Delivered energy and round-trip conversion losses through BESS cycle"
    )

register_energy_grid_pack()
