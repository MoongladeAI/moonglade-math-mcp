"""
Moonglade Deterministic Math Protocol - Municipal Spatial Domain Pack
Namespace: "municipal.spatial"
Priority: 50 (High-specialization municipal tier)

Covers:
- Exact 2D Planar Geometry (Shoelace Polygon Area, Circle Disc Area, Circumference <-> Diameter)
- Planar Euclidean Proximity & Circle Overlap Checks
- Bounding-Box Point Containment & Perpendicular Edge Distance
- Native Unit Conversion Integration (Square Metres <-> Hectares)
"""

from decimal import Decimal, ROUND_HALF_EVEN, getcontext
import json
from typing import Dict, Any, List, Optional, Tuple, Union

from mcp_math_engine.core import MathProof, PI, PRECISION, digest, fixed, to_decimal
from mcp_math_engine.registry import MathRegistry

getcontext().prec = 35
getcontext().rounding = ROUND_HALF_EVEN

class MunicipalSpatialPack:
    """Specialized mathematical pack for municipal cadastral and urban forestry calculations."""
    namespace = "municipal.spatial"
    priority = 50

    # -------------------------------------------------------------
    # 1. Circle Crown Disc Area
    # -------------------------------------------------------------
    @staticmethod
    def circle_area_from_diameter(diameter: Union[int, float, str], decimals: int = 2) -> MathProof:
        d = to_decimal(diameter)
        r = d / Decimal("2")
        exact_area = PI * r * r
        approx_area = fixed(exact_area, decimals)

        steps = [
            f"Input Diameter: {d} m",
            f"Radius r = d / 2 = {r} m",
            f"Formula: Area = pi * r^2 = {PI} * ({r})^2",
            f"Result to {PRECISION} significant digits: {exact_area} m²",
            f"Rounded ({decimals} decimals): {approx_area} m²"
        ]

        return MathProof(
            domain="municipal.spatial",
            operation="circle_area_from_diameter",
            inputs={"diameter": str(diameter), "decimals": decimals},
            exact_result=str(exact_area),
            approximate_result=f"{approx_area} m²",
            steps=steps
        )

    # -------------------------------------------------------------
    # 2. Diameter from Circumference
    # -------------------------------------------------------------
    @staticmethod
    def diameter_from_circumference(circumference: Union[int, float, str], decimals: int = 2) -> MathProof:
        c = to_decimal(circumference)
        exact_d = c / PI
        approx_d = fixed(exact_d, decimals)

        steps = [
            f"Input Circumference: {c} cm",
            f"Formula: d = C / pi = {c} / {PI}",
            f"Result to {PRECISION} significant digits: {exact_d} cm",
            f"Rounded ({decimals} decimals): {approx_d} cm"
        ]

        return MathProof(
            domain="municipal.spatial",
            operation="diameter_from_circumference",
            inputs={"circumference": str(circumference), "decimals": decimals},
            exact_result=str(exact_d),
            approximate_result=f"{approx_d} cm",
            steps=steps
        )

    # -------------------------------------------------------------
    # 3. Polygon Area via Shoelace Formula
    # -------------------------------------------------------------
    @staticmethod
    def polygon_area_shoelace(coordinates: List[Tuple[float, float]], target_unit: str = "hectare", decimals: int = 2) -> MathProof:
        n = len(coordinates)
        if n < 3:
            raise ValueError("Polygon must contain at least 3 vertices.")

        area_sum = Decimal("0")
        for i in range(n):
            j = (i + 1) % n
            xi, yi = Decimal(str(coordinates[i][0])), Decimal(str(coordinates[i][1]))
            xj, yj = Decimal(str(coordinates[j][0])), Decimal(str(coordinates[j][1]))
            area_sum += (xi * yj) - (xj * yi)

        area_sqm = abs(area_sum) / Decimal("2")

        if target_unit.lower() in ["hectare", "ha"]:
            area_target = area_sqm / Decimal("10000")
            unit_label = "hectares"
        elif target_unit.lower() in ["sqkm", "km2"]:
            area_target = area_sqm / Decimal("1000000")
            unit_label = "km²"
        else:
            area_target = area_sqm
            unit_label = "m²"

        approx_target = fixed(area_target, decimals)

        steps = [
            f"Vertices count: {n}",
            f"Gauss Area (Shoelace sum): {abs(area_sum)}",
            f"Planar Area: {area_sqm} m²",
            f"Converted to {unit_label} (divide by 10,000 for ha): {area_target}",
            f"Final Rounded ({decimals} decimals): {approx_target} {unit_label}"
        ]

        return MathProof(
            domain="municipal.spatial",
            operation="polygon_area_shoelace",
            inputs={"coordinates": [[str(x), str(y)] for x, y in coordinates], "target_unit": target_unit, "decimals": decimals},
            exact_result=f"{area_target} {unit_label}",
            approximate_result=f"{approx_target} {unit_label}",
            steps=steps
        )

    # -------------------------------------------------------------
    # 4. Circle Overlap & Edge Separation
    # -------------------------------------------------------------
    @staticmethod
    def circle_overlap(p1: Tuple[float, float], r1: float, p2: Tuple[float, float], r2: float, decimals: int = 2) -> MathProof:
        dx = Decimal(str(p1[0])) - Decimal(str(p2[0]))
        dy = Decimal(str(p1[1])) - Decimal(str(p2[1]))
        dist_sq = (dx * dx) + (dy * dy)
        dist = dist_sq.sqrt()

        sum_radii = Decimal(str(r1)) + Decimal(str(r2))
        overlaps = sum_radii > 0 and dist_sq < sum_radii * sum_radii
        gap = max(Decimal("0"), dist - sum_radii) if not overlaps else Decimal("0")

        steps = [
            f"Center 1: {p1}, Radius 1: {r1} m",
            f"Center 2: {p2}, Radius 2: {r2} m",
            f"Center-to-Center Euclidean Distance: {dist:.{decimals}f} m",
            f"Sum of Radii: {sum_radii:.{decimals}f} m",
            f"Overlaps (dist < sum_radii): {overlaps}",
            f"Nearest Edge Gap: {gap:.{decimals}f} m"
        ]

        exact_dict = {
            "overlaps": overlaps,
            "center_distance": f"{dist:.{decimals}f} m",
            "edge_gap": f"{gap:.{decimals}f} m"
        }

        return MathProof(
            domain="municipal.spatial",
            operation="circle_overlap",
            inputs={"p1": p1, "r1": r1, "p2": p2, "r2": r2, "decimals": decimals},
            exact_result=json.dumps(exact_dict),
            approximate_result=f"overlaps={overlaps}, gap={gap:.{decimals}f} m",
            steps=steps
        )

    # -------------------------------------------------------------
    # 5. Bounding Box Containment & Edge Crossing
    # -------------------------------------------------------------
    @staticmethod
    def bounding_box_containment(points: List[Tuple[str, float, float]], x_min: float, x_max: float, y_min: float, y_max: float, decimals: int = 2) -> MathProof:
        inside = []
        outside = []

        for pid, x, y in points:
            if x_min <= x <= x_max and y_min <= y <= y_max:
                inside.append(pid)
            else:
                dx = max(0.0, x_min - x) if x < x_min else max(0.0, x - x_max)
                dy = max(0.0, y_min - y) if y < y_min else max(0.0, y - y_max)
                dist_out = max(dx, dy)
                edge = "easting" if dx > dy else "northing"
                outside.append({"id": pid, "crossed_edge": edge, "distance_out": round(dist_out, decimals)})

        steps = [
            f"Total points evaluated: {len(points)}",
            f"Bounding Box: [{x_min} <= easting <= {x_max}], [{y_min} <= northing <= {y_max}]",
            f"Inside Count: {len(inside)}",
            f"Outside Count: {len(outside)}"
        ]
        if outside:
            for out in outside:
                steps.append(f"Outside Point {out['id']}: crossed {out['crossed_edge']} by {out['distance_out']} m")

        exact_dict = {
            "total": len(points),
            "inside_count": len(inside),
            "outside_count": len(outside),
            "outside_points": outside
        }

        return MathProof(
            domain="municipal.spatial",
            operation="bounding_box_containment",
            inputs={"point_count": len(points), "points_sha256": digest(points), "decimals": decimals, "box": [x_min, x_max, y_min, y_max]},
            exact_result=json.dumps(exact_dict),
            approximate_result=f"inside={len(inside)}, outside={len(outside)}",
            steps=steps
        )

def register_pack(registry: MathRegistry):
    """Registers the Municipal Spatial pack and operations into the Moonglade Math Registry."""
    pack = MunicipalSpatialPack()
    registry.register_module(pack.namespace, pack.priority, parent="basic", description="Municipal spatial and cadastral calculations")
    registry.register_operation("circle_area_from_diameter", pack.namespace, pack.circle_area_from_diameter)
    registry.register_operation("diameter_from_circumference", pack.namespace, pack.diameter_from_circumference)
    registry.register_operation("polygon_area_shoelace", pack.namespace, pack.polygon_area_shoelace)
    registry.register_operation("circle_overlap", pack.namespace, pack.circle_overlap)
    registry.register_operation("bounding_box_containment", pack.namespace, pack.bounding_box_containment)
