#!/usr/bin/env python3
"""Offline VODKA launcher log analyzer. Python 3.10+, standard library only."""
import argparse
import csv
import json
import re
import zipfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from statistics import median

STAMP = re.compile(r"\b\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?(?:Z|[+-]\d\d:\d\d)")
FIELD = re.compile(r"\b([A-Za-z_][A-Za-z_0-9]*)=(?:Some\()?(-?\d+)(?![\d.])(?:\))?(?=\s|$)")
POOL = re.compile(r"\bpools=(.*?)(?=\s+[a-z_]+=(?:Some\(|None|\d|[-]))")
HITCH_NUMBER = re.compile(r"\b(dt_ms|gpu_wait_ms|thin_wait_ms|pso_wait_ms|mip_relocated_mib)=(\d+(?:\.\d+)?)(?=\s|$)")
HITCH_KEYS = ("dt_ms", "gpu_wait_ms", "thin_wait_ms", "pso_wait_ms", "mip_relocated_mib", "mip_refused")
EVENTS = {
    "streamline_over_budget": "more than allowed by the VRAM budget",
    "rr_fallback_warning": "not bound in the last",
    "fg_no_inputs": 'reason="no_inputs"',
    "hitch": "hitch: frame interval exceeded",
    "null_descriptor": "left null",
    "indirect_drop": "indirect execution: dropped",
    "alias_policy": "alias pool: sharing policy selected",
    "alias_cleanup": "alias pool: cleared stale object views after a frame reset",
    "alias_layout": "laid out on the host",
    "weather_installed": "weather: dynamic weather & season fixes installed (11/11 hooks)",
    "weather_unlock": "weather: released orphaned lock",
    "season_sync": "weather: synced season",
    "rain_available": "rain fix: live toggle available",
    "rain_started": "rain fix: driving falling rain",
    "rain_released": "rain fix: released",
    "pressure_change": "streaming pressure: far streamed textures thinned",
}
# Match hostmem::POOLS. Never include arbitrary log field names in the bundle.
POOL_KEYS = tuple("pool_" + name for name in (
    "Streamed", "Textures", "Copies", "FedHeap", "Geometry", "RayTracing",
    "Bind", "FrameGen", "Sharpen", "RayReconstruction", "Upload", "ReadBack",
    "Diagnostics", "AliasPool",
))
EVENT_KEYS = {"hitch": HITCH_KEYS, "alias_cleanup": ("keys", "slots")}
KEYS = POOL_KEYS + (
    "unattributed_card_mb", "copy_bins", "copy_slab_live_mib", "copy_slab_retained_mib",
    "allocators_alive", "allocators_retired",
    "copies_owned_mb", "copies_mapped_win_mb", "rt_slabs", "rt_leased", "rt_slab_count",
    "rt_own_slabs", "rt_title_in_slabs", "rt_positions_held", "rt_positions_used",
    "rt_blocks_held", "rt_transient", "rt_live_tables", "compact_unread", "compacted",
    "prebuilt_compacted", "title_compacted", "placed_fixed_tiles_free_mb",
    "compacted_from_mb", "compacted_to_mb", "compactions_abandoned",
    "streamed_free_mib", "card_buffer_free_mib", "geometry_split", "geometry_heap_mib",
    "geometry_free_mib", "geometry_releases", "geometry_fallbacks",
    "free_in_layer_heaps_mb", "heaps_mb", "taken_mb", "kept_mb", "committed_mb",
    "card_mb", "budget_mb", "target_mb", "system_budget_mib",
    "window_peak_card_mib", "window_min_budget_mib", "min_headroom_mb",
    "budget_samples", "over_target_samples", "at_budget_samples",
    "level", "pool_mb", "pool_budget_mb", "dropped", "no_room",
    "moved", "moved_mb", "mip_no_fit", "mip_rejected", "mip_other",
    "window_refused", "ram_mb", "pc_ram_free_mb", "pc_commit_free_mb",
    "reserve_request_mib", "effective_margin_mib", "frame", "band_calls",
    "texture_detail_drop", "pipelines",
)


def stamp(line):
    m = STAMP.search(line)
    return datetime.fromisoformat(m.group().replace("Z", "+00:00")).astimezone(timezone.utc) if m else None


def fields(line):
    result = {k: int(v) for k, v in FIELD.findall(line)}
    m = POOL.search(line)
    if m:
        for name, count in re.findall(r"([A-Za-z][A-Za-z0-9]*)\s+(\d+)", m.group(1)):
            result["pool_" + name] = int(count)
    return result


CACHE_KEYS = (
    "shader_hits", "shader_misses", "shader_store_failures", "loaded_with_blob",
    "made_without", "no_entry", "damaged", "refused", "written", "pending_writes",
    "write_failed", "no_blob_from_host", "not_kept_no_room",
)
CACHE_PHASES = ("startup", "render phases")


def cache_checkpoint(line):
    # pipeline/blobs.rs reports cumulative counters, not per-phase increments.
    for phase in CACHE_PHASES:
        if f"pipelines: {phase} cache reuse" in line:
            raw = fields(line)
            counts = {k: raw[k] for k in CACHE_KEYS if k in raw and raw[k] >= 0}
            if "shader_hits" in counts and "shader_misses" in counts:
                total = counts["shader_hits"] + counts["shader_misses"]
                counts["hit_percent"] = round(100 * counts["shader_hits"] / total, 2) if total else None
                return phase, counts
    return None


def sessions(lines, include_cache_only=False):
    current = {"samples": [], "events": [], "cache": {}, "start": None, "end": None}
    output = []
    for line in lines:
        if line.startswith("[launcher] Play ") and not line.startswith("[launcher] Play finished"):
            if current["samples"] or (include_cache_only and current["cache"]):
                output.append(current)
            current = {"samples": [], "events": [], "cache": {}, "start": None, "end": None}
        t = stamp(line)
        if t is None:
            continue
        if current["start"] is None:
            current["start"] = t
        current["end"] = t
        if "cache reuse" in line and (checkpoint := cache_checkpoint(line)):
            phase, counts = checkpoint
            current["cache"][phase] = counts
        if "texture compaction: selected policy" in line:
            match = re.search(r"\bmode=(Off|Worker|Always|UnderPressure)\b", line)
            if match:
                current["compaction_mode"] = match[1]
        if "card memory summary" in line:
            f = fields(line)
            # 0.7.7 reports the same local-only slab gauges under new names.
            # Keep one value for each measurement, even in a mixed-format log.
            for new, old in (("copies_slab_live_mb", "copy_slab_live_mib"),
                             ("copies_slab_kept_mb", "copy_slab_retained_mib"),
                             ("placed_card_free_mb", "card_buffer_free_mib"),
                             ("placed_geometry_tiles_free_mb", "geometry_free_mib")):
                if new in f:
                    f.setdefault(old, f.pop(new))
            if "card_mb" in f and "budget_mb" in f:
                current["samples"].append({"time": t, **f})
        for kind, token in EVENTS.items():
            if token in line:
                event = {"time": t, "kind": kind, **fields(line)}
                if kind == "rain_available":
                    match = re.search(r"\benabled=(true|false)\b", line)
                    if match:
                        event["kind"] = "rain_initial_" + ("on" if match[1] == "true" else "off")
                if kind == "hitch":
                    event.update({k: float(v) for k, v in HITCH_NUMBER.findall(line)})
                if kind == "alias_policy":
                    for k in ("enabled", "source"):
                        m = re.search(r"\b" + k + r'="?([A-Za-z_]+)"?', line)
                        if m:
                            event[k] = m.group(1)
                current["events"].append(event)
    if current["samples"] or (include_cache_only and current["cache"]):
        output.append(current)
    return output


def hitch_summary(events):
    hitches = [e for e in events if e["kind"] == "hitch"]
    waits = [e for e in hitches if "gpu_wait_ms" in e]
    slow = [e for e in waits if e["gpu_wait_ms"] >= 50]
    measured = [e for e in slow if "mip_relocated_mib" in e and "mip_refused" in e]
    return {
        "logged": len(hitches),
        "gpu_wait_samples": len(waits),
        "gpu_wait_ge_50ms": len(slow),
        "slow_waits_with_mip_counters": len(measured),
        "slow_waits_with_relocations": sum(e["mip_relocated_mib"] > 0 for e in measured) if measured else None,
        "slow_waits_with_refusals": sum(e["mip_refused"] > 0 for e in measured) if measured else None,
    }


def pool_summary(samples):
    """Report observed values only. Absent pools may have no sample at an endpoint."""
    report = {}
    for key in POOL_KEYS:
        values = [s[key] for s in samples if key in s]
        if values:
            report[key.removeprefix("pool_")] = {
                "observations": len(values),
                "peak_mib": max(values),
                "last_mib": samples[-1].get(key),
                # Compare adjacent windows near the end to avoid startup allocations.
                "tail_delta_mib": (
                    median(values[-5:]) - median(values[-10:-5])
                    if len(samples) >= 10 and all(key in s for s in samples[-10:]) else None
                ),
            }
    return report


def metrics(session):
    samples = session["samples"]
    levels = Counter(s["level"] for s in samples if "level" in s)
    observed = [s for s in samples if s.get("budget_samples", 0) > 0]
    count = sum(s["budget_samples"] for s in observed)
    over = sum(s.get("at_budget_samples", 0) for s in observed)
    return {
        "start_utc": session["start"],
        "end_utc": session["end"],
        "cache": session["cache"],
        "compaction_mode": session.get("compaction_mode"),
        "hitches": hitch_summary(session["events"]),
        "memory_summaries": len(samples),
        "pools": pool_summary(samples),
        "median_used_mib": median(s["card_mb"] for s in samples),
        "peak_reported_mib": max(max(s["card_mb"], s.get("window_peak_card_mib", 0)) for s in samples),
        "min_paired_headroom_mib": min(
            (s.get("min_headroom_mb", s["budget_mb"] - s["card_mb"])
             for s in samples if s["budget_mb"] > 0 or "min_headroom_mb" in s),
            default=None,
        ),
        "pressure_summary_counts": dict(sorted(levels.items())),
        "budget_window_observations": count,
        "at_budget_window_observations": over,
        "event_counts": dict(Counter(e["kind"] for e in session["events"])),
        "alias_policy": [{k: v for k, v in e.items() if k != "kind"} for e in session["events"] if e["kind"] == "alias_policy"],
        "last_sample": samples[-1],
    }


def around(session, when, seconds):
    return {
        "marker_utc": when,
        "radius_seconds": seconds,
        "nearest_summary": min(session["samples"], key=lambda s: abs(s["time"] - when)),
        "summaries": [s for s in session["samples"] if abs((s["time"] - when).total_seconds()) <= seconds],
        "events": [e for e in session["events"] if abs((e["time"] - when).total_seconds()) <= seconds],
    }


def portable_session(session):
    """Keep only known numeric measurements and fixed event categories."""
    return {
        "start": session["start"], "end": session["end"], "cache": session["cache"],
        "samples": [
            {"time": row["time"], **{k: row[k] for k in KEYS if k in row}}
            for row in session["samples"]
        ],
        "compaction_mode": session.get("compaction_mode"),
        "events": [
            {"time": e["time"], "kind": e["kind"],
             **{k: e[k] for k in EVENT_KEYS.get(e["kind"], ()) if k in e}}
            for e in session["events"]
        ],
    }


def compare_sessions(selected):
    rows = []
    for i, session in enumerate(selected, 1):
        row = {"session": i, "start_utc": session["start"], "cache": session["cache"]}
        if session["samples"]:
            report = metrics(session)
            for key in ("compaction_mode", "hitches", "pools", "memory_summaries", "median_used_mib", "peak_reported_mib",
                        "min_paired_headroom_mib", "pressure_summary_counts"):
                row[key] = report[key]
        rows.append(row)
    return rows


def write_bundle(path, selected, when, radius):
    with zipfile.ZipFile(path, "x", compression=zipfile.ZIP_DEFLATED) as archive:
        if len(selected) > 1:
            archive.writestr("comparison.json", json.dumps(compare_sessions(selected), default=str, indent=2))
        for i, original in enumerate(selected, 1):
            session = portable_session(original)
            report = metrics(session)
            if when is not None:
                report["near_marker"] = around(session, when, radius)
            for name, data in (("summary", report), ("timeline", session)):
                archive.writestr(f"session-{i}/{name}.json", json.dumps(data, default=str, indent=2))


def self_test():
    sample = [
        "[launcher] Play test",
        "[stderr] 2026-01-01T10:00:00Z INFO alias pool: sharing policy selected enabled=true source=\"environment\" threshold_mib=10240",
        "[stderr] 2026-01-01T10:00:10Z INFO card memory summary pools=Textures 3000, Copies 1000 card_mb=9000 budget_mb=10000 level=0 budget_samples=900 at_budget_samples=0 min_headroom_mb=Some(500)",
        "[stderr] 2026-01-01T10:00:11Z pipelines: startup cache reuse shader_hits=0 shader_misses=0",
        "[stderr] 2026-01-01T10:00:12Z pipelines: render phases cache reuse shader_hits=10 shader_misses=10",
        "[stderr] 2026-01-01T10:00:13Z pipelines: render phases cache reuse shader_hits=30 shader_misses=10 refused=2 private_id=99",
        "[launcher] Play finished",
        "[launcher] Play test",
        "[stderr] 2026-01-01T11:00:00Z WARN hitch: frame interval exceeded",
        "[stderr] 2026-01-01T11:00:15Z INFO card memory summary card_mb=10200 budget_mb=10000 level=4 budget_samples=900 at_budget_samples=20 min_headroom_mb=-300 window_peak_card_mib=10300",
    ]
    runs = sessions(sample)
    assert len(runs) == 2
    compared = compare_sessions(runs)
    assert compared[0]["cache"]["startup"]["hit_percent"] is None
    assert compared[0]["cache"]["render phases"] == {
        "shader_hits": 30, "shader_misses": 10, "refused": 2, "hit_percent": 75.0,
    }
    assert compared[1]["cache"] == {}
    assert cache_checkpoint("pipelines: startup cache reuse shader_hits=3") is None
    assert not sessions(sample[3:6])
    assert len(sessions(sample[3:6], include_cache_only=True)) == 1
    assert runs[0]["samples"][0]["pool_Textures"] == 3000
    assert metrics(runs[0])["alias_policy"][0]["enabled"] == "true"
    assert metrics(runs[0])["min_paired_headroom_mib"] == 500
    assert metrics(runs[1])["peak_reported_mib"] == 10300
    assert metrics(runs[1])["event_counts"]["hitch"] == 1
    assert len(around(runs[1], stamp(sample[-1]), 20)["events"]) == 1
    probe = sessions([
        sample[2],
        "2026-01-01T10:00:11Z texture compaction: selected policy mode=Worker",
        "2026-01-01T10:00:12Z hitch: frame interval exceeded gpu_wait_ms=49.9 mip_relocated_mib=1.00 mip_refused=2",
        "2026-01-01T10:00:13Z hitch: frame interval exceeded gpu_wait_ms=50.0 mip_relocated_mib=0.25 mip_refused=0 private_id=42",
        "2026-01-01T10:00:14Z hitch: frame interval exceeded gpu_wait_ms=70.0 mip_relocated_mib=0.00 mip_refused=1",
        "2026-01-01T10:00:15Z hitch: frame interval exceeded gpu_wait_ms=80.0",
    ])[0]
    probe["samples"][0]["pool_Private"] = 123
    probe["samples"][0].update(fields(
        "unattributed_card_mb=-1 copy_bins=1 copy_slab_live_mib=100 copy_slab_retained_mib=117 "
        "allocators_alive=8 allocators_retired=0 geometry_split=1 geometry_heap_mib=Some(448) "
        "geometry_free_mib=Some(16) geometry_releases=52 geometry_fallbacks=0 "
        "streamed_free_mib=320 card_buffer_free_mib=None"
    ))
    probe["events"].append({"time": probe["start"], "kind": "alias_cleanup", "keys": 12, "slots": 7, "private_id": 25})
    safe = portable_session(probe)
    assert "pool_Private" not in str(safe)
    assert safe["samples"][0]["unattributed_card_mb"] == -1
    assert safe["samples"][0]["copy_slab_retained_mib"] == 117
    assert safe["samples"][0]["allocators_retired"] == 0
    assert safe["samples"][0]["geometry_heap_mib"] == 448
    assert safe["samples"][0]["geometry_free_mib"] == 16
    assert safe["samples"][0]["geometry_fallbacks"] == 0
    assert "card_buffer_free_mib" not in safe["samples"][0]
    assert safe["events"][-1]["slots"] == 7
    assert safe["events"][-1]["keys"] == 12
    assert metrics(safe)["pools"]["Textures"]["peak_mib"] == 3000
    assert metrics(safe)["pools"]["Textures"]["tail_delta_mib"] is None
    tail = [{"pool_AliasPool": n} for n in [876] * 5 + [1430] * 4 + [1484]]
    assert pool_summary(tail)["AliasPool"] == {
        "observations": 10, "peak_mib": 1484, "last_mib": 1484, "tail_delta_mib": 554,
    }
    tail[6] = {}
    assert pool_summary(tail)["AliasPool"]["tail_delta_mib"] is None
    assert pool_summary(tail + [{}])["AliasPool"]["last_mib"] is None
    assert safe["compaction_mode"] == "Worker"
    assert "private_id" not in str(safe)
    assert metrics(safe)["hitches"] == {
        "logged": 4, "gpu_wait_samples": 4, "gpu_wait_ge_50ms": 3,
        "slow_waits_with_mip_counters": 2, "slow_waits_with_relocations": 1,
        "slow_waits_with_refusals": 1,
    }
    assert metrics(runs[1])["hitches"]["slow_waits_with_refusals"] is None
    from tempfile import TemporaryDirectory
    runs[0]["samples"][0]["private_id"] = 123456
    with TemporaryDirectory() as folder:
        path = Path(folder) / "report.zip"
        write_bundle(path, runs, None, 60)
        with zipfile.ZipFile(path) as archive:
            assert len(archive.namelist()) == 5
            assert json.loads(archive.read("session-1/timeline.json"))["samples"][0]["pool_Copies"] == 1000
            assert json.loads(archive.read("comparison.json"))[0]["cache"] == compared[0]["cache"]
            assert all(b"private_id" not in archive.read(n) for n in archive.namelist())
            assert json.loads(archive.read("session-2/summary.json"))["peak_reported_mib"] == 10300
    current = sessions([
        "2026-01-01T10:00:01Z weather: dynamic weather & season fixes installed (11/11 hooks)",
        "2026-01-01T10:00:02Z rain fix: live toggle available enabled=false",
        "2026-01-01T10:00:03Z rain fix: driving falling rain private_id=414",
        "2026-01-01T10:00:04Z rain fix: released",
        "2026-01-01T10:00:10Z card memory summary card_mb=11200 budget_mb=11400 "
        "copies_slab_live_mb=90 copies_slab_kept_mb=128 rt_slabs=215 rt_leased=167 "
        "placed_geometry_tiles_free_mb=Some(4) placed_card_free_mb=8 prebuilt_compacted=6 "
        "title_compacted=7 private_id=414"
    ])[0]
    row = portable_session(current)["samples"][0]
    assert [e["kind"] for e in portable_session(current)["events"]] == [
        "weather_installed", "rain_initial_off", "rain_started", "rain_released"]
    assert row["card_buffer_free_mib"] == 8 and row["geometry_free_mib"] == 4
    assert row["prebuilt_compacted"] == 6 and row["title_compacted"] == 7
    assert row["copy_slab_live_mib"] == 90 and row["copy_slab_retained_mib"] == 128
    assert row["rt_slabs"] == 215 and row["rt_leased"] == 167
    assert row["geometry_free_mib"] == 4 and "private_id" not in row
    assert "copies_slab_live_mb" not in current["samples"][0]
    missing = sessions(["2026-01-01T10:00:10Z card memory summary card_mb=9000 budget_mb=0"])
    assert metrics(missing[0])["min_paired_headroom_mib"] is None
    print("Self-test passed")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("log", nargs="?", type=Path)
    p.add_argument("--compare", action="store_true", help="Compare sessions, including cache-only startups")
    p.add_argument("--all", action="store_true", help="Summarize every session with memory telemetry")
    p.add_argument("--at", help="Flicker timestamp, ISO 8601 with explicit offset or Z")
    p.add_argument("--radius", type=int, default=60, help="Event window in seconds")
    p.add_argument("--bundle", type=Path, help="Create a new local ZIP of allowlisted telemetry")
    p.add_argument("--csv", type=Path, help="Save summary samples from selected sessions")
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args()
    if args.self_test:
        self_test()
        return
    if not args.log:
        p.error("log is required unless --self-test is used")
    if args.radius < 0:
        p.error("--radius cannot be negative")
    with args.log.open(encoding="utf-8-sig", errors="replace") as stream:
        runs = sessions(stream, include_cache_only=args.compare)
    if args.compare:
        if args.all or args.at or args.csv or args.bundle:
            p.error("Use --compare alone or --all --bundle for a multi-session ZIP")
        if not runs:
            p.error("No cache checkpoints or memory summaries found")
        print(json.dumps(compare_sessions(runs), default=str, indent=2))
        return
    if not runs:
        p.error("No card memory summaries found")
    selected = runs if args.all else runs[-1:]
    when = None
    if args.at:
        try:
            when = datetime.fromisoformat(args.at.replace("Z", "+00:00"))
            if when.utcoffset() is None:
                raise ValueError()
        except ValueError:
            p.error("--at needs an ISO 8601 timestamp with timezone, e.g. 2026-01-01T21:30:00+03:00")
        when = when.astimezone(timezone.utc)
        matched = [s for s in runs if s["start"] <= when <= s["end"]]
        if not matched:
            p.error("Marker is outside the recorded sessions")
        selected = matched
    output = [metrics(s) for s in selected]
    if args.at:
        for report, session in zip(output, selected):
            report["near_marker"] = around(session, when, args.radius)
    if args.bundle:
        try:
            write_bundle(args.bundle, selected, when, args.radius)
        except FileExistsError:
            p.error("Bundle already exists, choose another name")
    if args.csv:
        rows = [{"session": i, **row} for i, session in enumerate(selected, 1) for row in session["samples"]]
        columns = ["session", "time", *KEYS]
        extras = sorted(set().union(*(row.keys() for row in rows)) - set(columns))
        with args.csv.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=columns + extras)
            writer.writeheader()
            writer.writerows(rows)
    print(json.dumps(output if args.all else output[-1], default=str, indent=2))


if __name__ == "__main__":
    main()
