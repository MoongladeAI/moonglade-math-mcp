"""
Moonglade Deterministic Math Protocol - Transit Mobility Domain Pack
Namespace: "transit.mobility"
Priority: 50

Covers:
- GTFS Past-Midnight Time Conversions (27:49 -> 03:49 AM +1 day)
- Schedule Exception Merging & Active Trip Set Cardinality
- End-to-End Scheduled Trip Duration (seconds & minutes)
- Bicycle & Wheelchair Accessibility Proportions
"""

from decimal import Decimal, ROUND_HALF_EVEN, getcontext
import json
from typing import Dict, Any, List, Optional, Tuple, Union, Set

from mcp_math_engine.core import MathProof, digest, to_decimal
from mcp_math_engine.registry import MathRegistry

getcontext().prec = 35
getcontext().rounding = ROUND_HALF_EVEN

class TransitMobilityPack:
    """Specialized mathematical pack for transit schedules, GTFS models, and mobility analytics."""
    namespace = "transit.mobility"
    priority = 50

    @staticmethod
    def parse_past_midnight_time(gtfs_time_str: str) -> MathProof:
        parts = gtfs_time_str.strip().split(":")
        hours = int(parts[0])
        minutes = int(parts[1]) if len(parts) > 1 else 0
        seconds = int(parts[2]) if len(parts) > 2 else 0

        day_offset = hours // 24
        clock_hours = hours % 24
        period = "AM" if clock_hours < 12 else "PM"
        h12 = clock_hours % 12 or 12

        clock_24 = f"{clock_hours:02d}:{minutes:02d}"
        clock_12 = f"{h12:02d}:{minutes:02d} {period}"
        day_text = "same day" if day_offset == 0 else f"+{day_offset} day(s) (following calendar date)"

        steps = [
            f"Input GTFS Time: {gtfs_time_str}",
            f"Parsed Hours: {hours}, Minutes: {minutes}, Seconds: {seconds}",
            f"Day Offset: {day_offset} ({day_text})",
            f"Standard 24h Clock: {clock_24}",
            f"Standard 12h Clock: {clock_12}"
        ]

        result_dict = {
            "clock_24h": clock_24,
            "clock_12h": clock_12,
            "day_offset": day_offset,
            "day_text": day_text
        }

        return MathProof(
            domain="transit.mobility",
            operation="parse_past_midnight_time",
            inputs={"gtfs_time_str": gtfs_time_str},
            exact_result=json.dumps(result_dict),
            approximate_result=f"{clock_12} on {day_text}",
            steps=steps
        )

    @staticmethod
    def schedule_active_trips(baseline_services: Set[str], exception_additions: Set[str], exception_removals: Set[str], trip_service_map: Dict[str, str]) -> MathProof:
        active_services = (set(baseline_services) - set(exception_removals)) | set(exception_additions)
        active_trips = sum(1 for trip_id, svc in trip_service_map.items() if svc in active_services)
        baseline_trips = sum(1 for trip_id, svc in trip_service_map.items() if svc in baseline_services)

        steps = [
            f"Baseline Services Count: {len(baseline_services)}",
            f"Exception Additions: {len(exception_additions)}",
            f"Exception Removals: {len(exception_removals)}",
            f"Active Services Resulting: {len(active_services)}",
            f"Baseline Trips (without exceptions): {baseline_trips}",
            f"Active Trips (with exceptions applied): {active_trips}"
        ]

        result_dict = {
            "active_services_count": len(active_services),
            "baseline_trips": baseline_trips,
            "active_trips": active_trips
        }

        return MathProof(
            domain="transit.mobility",
            operation="schedule_active_trips",
            inputs={
                "baseline_services": sorted(baseline_services),
                "additions": sorted(exception_additions),
                "removals": sorted(exception_removals),
                "trip_count": len(trip_service_map),
                "trip_service_map_sha256": digest(trip_service_map)
            },
            exact_result=json.dumps(result_dict),
            approximate_result=f"active_trips={active_trips}, baseline={baseline_trips}",
            steps=steps
        )

    @staticmethod
    def trip_duration_seconds(start_time_str: str, end_time_str: str) -> MathProof:
        def to_sec(t):
            p = [int(x) for x in t.strip().split(":")]
            return p[0] * 3600 + p[1] * 60 + (p[2] if len(p) > 2 else 0)

        s_sec = to_sec(start_time_str)
        e_sec = to_sec(end_time_str)
        delta_sec = e_sec - s_sec
        minutes = delta_sec / 60.0

        steps = [
            f"Start Time: {start_time_str} ({s_sec} seconds from service start)",
            f"End Time: {end_time_str} ({e_sec} seconds from service start)",
            f"Delta Seconds: {delta_sec} s",
            f"Minutes: {minutes:.2f} min"
        ]

        return MathProof(
            domain="transit.mobility",
            operation="trip_duration_seconds",
            inputs={"start_time": start_time_str, "end_time": end_time_str},
            exact_result=f"{delta_sec} seconds",
            approximate_result=f"{delta_sec}s ({minutes:.2f}m)",
            steps=steps
        )

def register_pack(registry: MathRegistry):
    pack = TransitMobilityPack()
    registry.register_module(pack.namespace, pack.priority, parent="basic", description="GTFS transit and mobility calculations")
    registry.register_operation("parse_past_midnight_time", pack.namespace, pack.parse_past_midnight_time)
    registry.register_operation("schedule_active_trips", pack.namespace, pack.schedule_active_trips)
    registry.register_operation("trip_duration_seconds", pack.namespace, pack.trip_duration_seconds)
