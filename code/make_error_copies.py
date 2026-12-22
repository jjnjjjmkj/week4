#!/usr/bin/env python3
"""任务 2：从合法原件生成两份错误副本。"""

from copy import deepcopy

from site_common import CODE_DIR, DEFAULT_MAP_ID, dump_yaml, load_yaml


def main():
    site_path = CODE_DIR / DEFAULT_MAP_ID / "site.yaml"
    waypoints_path = CODE_DIR / DEFAULT_MAP_ID / "waypoints.yaml"
    errors_dir = CODE_DIR / "errors"
    errors_dir.mkdir(parents=True, exist_ok=True)

    site = load_yaml(site_path)
    waypoints = load_yaml(waypoints_path)

    # 副本 1：缺少必填字段 name。
    missing = deepcopy(waypoints)
    del missing["points"][0]["name"]
    missing_path = errors_dir / "waypoints_missing_name.yaml"
    dump_yaml(missing_path, missing)

    # 副本 2：坐标越过 xmax。
    out_of_bounds = deepcopy(waypoints)
    out_of_bounds["points"][0]["x"] = float(site["bounds"]["xmax"]) + 0.5
    out_path = errors_dir / "waypoints_out_of_bounds.yaml"
    dump_yaml(out_path, out_of_bounds)

    print(f"已生成缺少必填字段副本: {missing_path}")
    print(f"  删除字段: points[0].name")
    print(f"已生成坐标越界副本: {out_path}")
    print(f"  points[0].x = {out_of_bounds['points'][0]['x']} > xmax = {site['bounds']['xmax']}")


if __name__ == "__main__":
    main()
