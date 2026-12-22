#!/usr/bin/env python3
"""任务 3：对通过校验的点输出 goal_preview.json。"""

import argparse
import json
import sys

from site_common import CODE_DIR, DEFAULT_MAP_ID, yaw_quaternion
from validate_site import format_check, validate_files


def main():
    parser = argparse.ArgumentParser(description="导出 Week4 目标位姿预览")
    parser.add_argument("--map-id", default=DEFAULT_MAP_ID, help="场地/地图标识")
    args = parser.parse_args()

    site_path = CODE_DIR / args.map_id / "site.yaml"
    waypoints_path = CODE_DIR / args.map_id / "waypoints.yaml"
    checks, site, waypoints = validate_files(site_path, waypoints_path, expected_map_id=args.map_id)
    failed = [check for check in checks if not check.passed]
    if failed:
        print("校验未通过，拒绝导出目标。")
        print(format_check(checks))
        sys.exit(1)

    point = waypoints["points"][0]
    orientation = yaw_quaternion(float(point["yaw"]))
    goal = {
        "name": point["name"],
        "frame_id": waypoints["frame"],
        "position": {
            "x": float(point["x"]),
            "y": float(point["y"]),
            "z": 0.0,
        },
        "orientation": {
            "x": orientation["x"],
            "y": orientation["y"],
            "z": orientation["z"],
            "w": orientation["w"],
        },
    }

    out_path = CODE_DIR / args.map_id / "goal_preview.json"
    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump(goal, handle, ensure_ascii=False, indent=2)
        handle.write("\n")

    print("校验结果: 通过")
    print(f"目标名称: {goal['name']}")
    print(f"参考系: {goal['frame_id']}")
    print(f"位置: ({goal['position']['x']}, {goal['position']['y']}, {goal['position']['z']}) m")
    print(
        "四元数: "
        f"({goal['orientation']['x']}, {goal['orientation']['y']}, "
        f"{goal['orientation']['z']}, {goal['orientation']['w']})"
    )
    print(f"已写出: {out_path}")


if __name__ == "__main__":
    main()
