#!/usr/bin/env python3
"""任务 3：从正确目标复制出位置合法但朝向错误的副本。"""

import argparse
import copy
import json
from pathlib import Path

from site_common import (
    CODE_DIR,
    DEFAULT_MAP_ID,
    point_inside_bounds,
    quaternion_yaw_deg,
    wrap_angle_deg,
    yaw_quaternion,
)
from site_common import load_yaml


def main():
    parser = argparse.ArgumentParser(description="生成错误朝向 goal_preview 副本")
    parser.add_argument("--map-id", default=DEFAULT_MAP_ID)
    parser.add_argument("--goal", default=None, help="正确目标 JSON，默认 code/<map-id>/goal_preview.json")
    parser.add_argument("--offset-deg", type=float, default=20.0, help="在正确 yaw 上加的角度")
    parser.add_argument("--output", default=None, help="输出 JSON")
    args = parser.parse_args()

    goal_path = Path(args.goal) if args.goal else CODE_DIR / args.map_id / "goal_preview.json"
    out_path = (
        Path(args.output)
        if args.output
        else CODE_DIR / args.map_id / "goal_preview_wrong_yaw.json"
    )
    site = load_yaml(CODE_DIR / args.map_id / "site.yaml")

    with open(goal_path, "r", encoding="utf-8") as handle:
        goal = json.load(handle)

    base_yaw = quaternion_yaw_deg(goal["orientation"])
    wrong_yaw = wrap_angle_deg(base_yaw + args.offset_deg)
    wrong = copy.deepcopy(goal)
    wrong["orientation"] = yaw_quaternion(wrong_yaw)

    position = goal["position"]
    legal = point_inside_bounds(position, site["bounds"])
    if not legal:
        raise SystemExit("错误副本的位置不在停车区内，无法满足“位置合法但朝向错误”的要求")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump(wrong, handle, ensure_ascii=False, indent=2)
        handle.write("\n")

    print(f"基准 yaw（由正确目标四元数读回）: {base_yaw:.12f}°")
    print(f"偏移: {args.offset_deg:+.1f}°")
    print(f"错误 yaw: {wrong_yaw:.12f}°")
    print(f"位置仍在停车区: {legal}")
    print(f"位置保持: ({position['x']}, {position['y']}, {position['z']}) m")
    print(f"已写出: {out_path}")


if __name__ == "__main__":
    main()
