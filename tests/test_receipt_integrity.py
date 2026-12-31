"""Receipts must identify the calculation, and "exact" results must not pass through binary floats."""

import json
import threading
from decimal import Decimal

from mcp_math_engine import engine

PI_50 = "3.1415926535897932384626433832795028841971693993751"


def test_polygons_with_equal_area_have_different_receipts():
    square = engine.execute("polygon_area_shoelace", coordinates=[[0, 0], [100, 0], [100, 100], [0, 100]])
    strip = engine.execute("polygon_area_shoelace", coordinates=[[0, 0], [200, 0], [200, 50], [0, 50]])
    assert square.exact_result == strip.exact_result
    assert square.proof_hash != strip.proof_hash
    assert square.inputs["coordinates"][2] == ["100", "100"]


def test_point_sets_with_equal_counts_have_different_receipts():
    box = dict(x_min=0, x_max=10, y_min=0, y_max=10)
    a = engine.execute("bounding_box_containment", points=[["t1", 1, 1]], **box)
    b = engine.execute("bounding_box_containment", points=[["t2", 9, 9]], **box)
    assert a.exact_result == b.exact_result
    assert a.proof_hash != b.proof_hash


def test_trip_sets_with_equal_counts_have_different_receipts():
    base = dict(baseline_services=["wk"], exception_additions=[], exception_removals=[])
    a = engine.execute("schedule_active_trips", trip_service_map={"t1": "wk"}, **base)
    b = engine.execute("schedule_active_trips", trip_service_map={"t2": "wk"}, **base)
    assert a.exact_result == b.exact_result
    assert a.proof_hash != b.proof_hash


def test_trip_receipt_ignores_the_order_services_are_given():
    rest = dict(exception_additions=[], exception_removals=[], trip_service_map={"t1": "a"})
    a = engine.execute("schedule_active_trips", baseline_services=["a", "b"], **rest)
    b = engine.execute("schedule_active_trips", baseline_services=["b", "a"], **rest)
    assert a.proof_hash == b.proof_hash


def test_sector_share_records_the_figures_compared():
    p = engine.execute("sector_share_comparison", city_a_res="1", city_a_tot="2", city_b_res="1", city_b_tot="4")
    assert p.inputs["city_a_res"] == "1" and p.inputs["city_b_tot"] == "4"


def test_circle_results_use_pi_beyond_float_precision():
    d = engine.execute("diameter_from_circumference", circumference="100")
    assert d.exact_result == "31.830988618379067153776752674502872"
    a = engine.execute("circle_area_from_diameter", diameter="2")
    assert a.exact_result == str(+Decimal(PI_50).quantize(Decimal("1e-34")))


def test_circle_overlap_is_decided_exactly():
    # Centres 1e-20 further apart than the radii reach: a float square root cannot see the gap.
    p = engine.execute("circle_overlap", p1=["0", "0"], r1="1", p2=["2.00000000000000000001", "0"], r2="1")
    assert json.loads(p.exact_result)["overlaps"] is False
    q = engine.execute("circle_overlap", p1=["0", "0"], r1="1", p2=["1.99999999999999999999", "0"], r2="1")
    assert json.loads(q.exact_result)["overlaps"] is True


def test_money_rounds_half_even_from_the_decimal_value():
    p = engine.execute("bim_space_cost", area_sqm="1", rate_per_sqm="2.675", budget="10")
    assert json.loads(p.exact_result)["total_charge"] == "€2.68"  # float 2.675 is below the half


def test_results_do_not_depend_on_the_calling_thread():
    main = engine.execute("diameter_from_circumference", circumference="100").proof_hash
    seen = []
    t = threading.Thread(
        target=lambda: seen.append(engine.execute("diameter_from_circumference", circumference="100").proof_hash)
    )
    t.start()
    t.join()
    assert seen == [main]
