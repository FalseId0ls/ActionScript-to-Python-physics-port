#!/usr/bin/env python3
"""Add the read-only O arsenal and P turn-order overlays to a V5 Wormix SWF."""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
ENGINE_PATH = ROOT / "arena_patch_all_fixed.py"


def load_engine():
    spec = importlib.util.spec_from_file_location("arena_patch_all_fixed", ENGINE_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Unable to load AVM2 patch engine")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build(source: bytes):
    engine = load_engine()
    opponent = engine._import_engine(engine._OPPONENT_SOURCE, "readonly_p_o_overlay")
    result, arsenal = opponent.add_opponent_view_v8(source, "keep")
    # The verified P v3 hook is built against the v12 O/Q overlay. Q retains
    # the game's native weapon menu on our turn and is read-only off-turn.
    result, self_arsenal = engine.patch_self_arsenal_q(
        result, compression="keep", engine=opponent
    )
    result, turn_order = engine.patch_opponent_turn_order_p(
        result, compression="keep", engine=opponent
    )

    raw_source, _ = opponent.unpack_swf(source)
    raw_result, _ = opponent.unpack_swf(result)
    source_other = [
        bytes(raw_source[start:end])
        for kind, start, _data_start, end in opponent.swf_tag_records(raw_source)
        if kind != 82
    ]
    result_other = [
        bytes(raw_result[start:end])
        for kind, start, _data_start, end in opponent.swf_tag_records(raw_result)
        if kind != 82
    ]
    if source_other != result_other:
        raise ValueError("A non-DoABC SWF tag changed")
    if not opponent._already_visual_overlay(result):
        raise ValueError("O arsenal overlay is missing after patch")

    report = {
        "status": "static-pass",
        "source_sha256": sha256(source),
        "output_sha256": sha256(result),
        "output_bytes": len(result),
        "features": {
            "existing_picker": "Ü toggle, 5 reopen, 6-9/tap target selection, HP/ID/Dodge count",
            "O": "read-only first-opponent battle backpack",
            "Q": "native own-turn menu; read-only local backpack off-turn",
            "P": "turn-order prediction with temporary SIM OUT rows and scene arrow",
        },
        "opponent_arsenal": arsenal,
        "self_arsenal": self_arsenal,
        "turn_order": turn_order,
        "bag_lifecycle": "not applied: latest V5 lifecycle bytecode differs from the verified original",
        "non_abc_tags_preserved": True,
        "runtime_tested": False,
    }
    return result, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    source = args.input.read_bytes()
    result, report = build(source)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(result)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
