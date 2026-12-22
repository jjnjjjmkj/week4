#!/usr/bin/env python3
"""任务 2：校验 site.yaml 与 waypoints.yaml 的格式和停车边界。"""

import argparse
from dataclasses import dataclass
import math
from pathlib import Path
import sys

import yaml

from site_common import CODE_DIR, DEFAULT_MAP_ID, WEEK4_ROOT, load_yaml


@dataclass
class Check:
    item: str
    passed: bool
    detail: str


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _is_finite_number(value):
    return _is_number(value) and math.isfinite(float(value))


def _join_names(names):
    return "、".join(names)


def load_mapping(path):
    """用 yaml.safe_load 读取文件，返回 (数据, 错误信息)。"""
    try:
        data = load_yaml(path)
    except FileNotFoundError:
        return None, f"文件不存在: {path}"
    except OSError as exc:
        return None, f"无法读取: {exc}"
    except yaml.YAMLError as exc:
        return None, f"YAML 解析错误: {exc}"
    if not isinstance(data, dict):
        return None, "顶层必须是映射（mapping）"
    return data, None


def _check(checks, item, passed, detail):
    checks.append(Check(item=item, passed=bool(passed), detail=detail))


def validate_mappings(site, waypoints, expected_map_id=None):
    checks = []

    # site.yaml 顶层
    site_required = ["map_id", "bounds", "device"]
    missing = [key for key in site_required if key not in site]
    _check(
        checks,
        "site.yaml 顶层必填字段",
        not missing,
        "map_id、bounds、device 齐全" if not missing else f"缺少: {_join_names(missing)}",
    )

    map_id = site.get("map_id")
    if not isinstance(map_id, str) or not map_id.strip():
        _check(checks, "地图标识", False, "site.map_id 缺失、为空或不是字符串")
    elif expected_map_id is not None and map_id != expected_map_id:
        _check(checks, "地图标识", False, f"site.map_id='{map_id}'，与场地标识 '{expected_map_id}' 不一致")
    else:
        _check(checks, "地图标识", True, f"site.map_id='{map_id}'")

    bounds = site.get("bounds")
    if not isinstance(bounds, dict):
        _check(checks, "site.bounds 格式", False, "site.bounds 缺失或不是映射")
        bounds = None
    else:
        _check(checks, "site.bounds 格式", True, "site.bounds 为映射")

    if bounds is not None:
        bounds_required = ["xmin", "xmax", "ymin", "ymax"]
        missing = [key for key in bounds_required if key not in bounds]
        _check(
            checks,
            "site.bounds 必填字段",
            not missing,
            "xmin、xmax、ymin、ymax 齐全" if not missing else f"缺少: {_join_names(missing)}",
        )
        bad = []
        values = []
        for key in bounds_required:
            if key in bounds:
                if _is_finite_number(bounds[key]):
                    values.append(f"{key}={bounds[key]}")
                else:
                    bad.append(f"{key}={bounds[key]!r}")
        _check(
            checks,
            "site.bounds 有限数值",
            not missing and not bad,
            _join_names(values) if not bad and not missing else
            ("缺少字段" if missing else f"非有限数值: {', '.join(bad)}"),
        )
        if not missing and not bad:
            order_ok = bounds["xmin"] < bounds["xmax"] and bounds["ymin"] < bounds["ymax"]
            _check(
                checks,
                "边界顺序",
                order_ok,
                f"xmin={bounds['xmin']} < xmax={bounds['xmax']}，"
                f"ymin={bounds['ymin']} < ymax={bounds['ymax']}"
                if order_ok
                else "需满足 xmin < xmax 且 ymin < ymax",
            )
        else:
            _check(checks, "边界顺序", False, "边界字段缺失或含非有限数值，无法检查顺序")

    device = site.get("device")
    if not isinstance(device, dict):
        _check(checks, "site.device 格式", False, "site.device 缺失或不是映射")
        device = None
    else:
        _check(checks, "site.device 格式", True, "site.device 为映射")

    if device is not None:
        device_required = ["x", "y"]
        missing = [key for key in device_required if key not in device]
        _check(
            checks,
            "site.device 必填字段",
            not missing,
            "x、y 齐全" if not missing else f"缺少: {_join_names(missing)}",
        )
        bad = []
        values = []
        for key in device_required:
            if key in device:
                if _is_finite_number(device[key]):
                    values.append(f"{key}={device[key]}")
                else:
                    bad.append(f"{key}={device[key]!r}")
        _check(
            checks,
            "site.device 有限数值",
            not missing and not bad,
            _join_names(values) if not bad and not missing else
            ("缺少字段" if missing else f"非有限数值: {', '.join(bad)}"),
        )

    # waypoints.yaml
    waypoints_required = ["frame", "points"]
    missing = [key for key in waypoints_required if key not in waypoints]
    _check(
        checks,
        "waypoints.yaml 顶层必填字段",
        not missing,
        "frame、points 齐全" if not missing else f"缺少: {_join_names(missing)}",
    )

    frame = waypoints.get("frame")
    if frame is None:
        _check(checks, "参考系", False, "frame 缺失")
    else:
        _check(checks, "参考系", frame == "map", f"frame={frame!r}，应为 'map'")

    points = waypoints.get("points")
    single_list = isinstance(points, list) and len(points) == 1
    if not isinstance(points, list):
        detail = "points 缺失或不是列表"
    elif len(points) == 0:
        detail = "points 是空列表"
    else:
        detail = f"points 是列表，长度 = {len(points)}"
    _check(checks, "单点列表", single_list, detail)

    if isinstance(points, list) and len(points) > 0:
        point = points[0]
    else:
        point = None

    if not isinstance(point, dict):
        _check(checks, "points[0] 格式", False, "points[0] 缺失或不是映射")
        point = None
    else:
        _check(checks, "points[0] 格式", True, "points[0] 为映射")

    point_required = ["name", "x", "y", "yaw"]
    if point is None:
        _check(checks, "points[0] 必填字段", False, "无法读取 points[0]")
    else:
        missing = [key for key in point_required if key not in point]
        _check(
            checks,
            "points[0] 必填字段",
            not missing,
            "name、x、y、yaw 齐全" if not missing else f"缺少: {_join_names(missing)}",
        )

    name = point.get("name") if point is not None else None
    name_ok = isinstance(name, str) and bool(name.strip())
    _check(
        checks,
        "名称非空",
        name_ok,
        f"name={name!r}" if name is not None else "name 缺失",
    )

    if point is None:
        _check(checks, "点位有限数值", False, "无法读取 points[0]")
    else:
        bad = []
        values = []
        for key in ["x", "y", "yaw"]:
            if key not in point:
                bad.append(f"{key} 缺失")
            elif _is_finite_number(point[key]):
                values.append(f"{key}={point[key]}")
            else:
                bad.append(f"{key}={point[key]!r}")
        _check(
            checks,
            "点位有限数值",
            not bad,
            _join_names(values) if not bad else "；".join(bad),
        )

    if point is None or bounds is None or any(key not in point for key in ["x", "y"]):
        _check(checks, "点位在闭区间内", False, "点位或边界字段不足，无法检查")
    elif not (_is_finite_number(point["x"]) and _is_finite_number(point["y"])):
        _check(checks, "点位在闭区间内", False, "点位 x/y 不是有限数值")
    elif not all(key in bounds and _is_finite_number(bounds[key]) for key in ["xmin", "xmax", "ymin", "ymax"]):
        _check(checks, "点位在闭区间内", False, "边界字段不足，无法检查")
    else:
        x_ok = bounds["xmin"] <= point["x"] <= bounds["xmax"]
        y_ok = bounds["ymin"] <= point["y"] <= bounds["ymax"]
        if x_ok and y_ok:
            detail = (
                f"x={point['x']} ∈ [{bounds['xmin']}, {bounds['xmax']}], "
                f"y={point['y']} ∈ [{bounds['ymin']}, {bounds['ymax']}]"
            )
        else:
            problems = []
            if not x_ok:
                problems.append(f"x={point['x']} 不在 [{bounds['xmin']}, {bounds['xmax']}] 内")
            if not y_ok:
                problems.append(f"y={point['y']} 不在 [{bounds['ymin']}, {bounds['ymax']}] 内")
            detail = "；".join(problems)
        _check(checks, "点位在闭区间内", x_ok and y_ok, detail)

    # 设备位置虽然不要求位于停车区，但必须是有限数值；此处只补充 x/y 存在性。
    return checks


def validate_files(site_path, waypoints_path, expected_map_id=None):
    checks = []
    site, site_error = load_mapping(site_path)
    _check(
        checks,
        "site.yaml 可读且为映射",
        site_error is None,
        "yaml.safe_load 成功，顶层为映射" if site_error is None else site_error,
    )
    waypoints, waypoints_error = load_mapping(waypoints_path)
    _check(
        checks,
        "waypoints.yaml 可读且为映射",
        waypoints_error is None,
        "yaml.safe_load 成功，顶层为映射" if waypoints_error is None else waypoints_error,
    )
    if site is not None and waypoints is not None:
        checks.extend(validate_mappings(site, waypoints, expected_map_id=expected_map_id))
    return checks, site, waypoints


def format_check(checks, title=None):
    lines = []
    if title:
        lines.append(title)
    for idx, check in enumerate(checks, start=1):
        status = "通过" if check.passed else "失败"
        lines.append(f"{idx:>2}. [{status}] {check.item}: {check.detail}")
    passed = sum(1 for check in checks if check.passed)
    lines.append(f"结果: {'通过' if passed == len(checks) else '未通过'} ({passed}/{len(checks)})")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="校验 Week4 场地与点位 YAML")
    parser.add_argument("--map-id", default=DEFAULT_MAP_ID, help="场地/地图标识，默认 site_a")
    parser.add_argument("--site", default=None, help="site.yaml 路径，默认 code/<map-id>/site.yaml")
    parser.add_argument("--waypoints", default=None, help="waypoints.yaml 路径，默认同场地目录")
    args = parser.parse_args()

    site_path = Path(args.site) if args.site else CODE_DIR / args.map_id / "site.yaml"
    waypoints_path = (
        Path(args.waypoints)
        if args.waypoints
        else CODE_DIR / args.map_id / "waypoints.yaml"
    )

    checks, _, _ = validate_files(site_path, waypoints_path, expected_map_id=args.map_id)
    print(f"场地: {args.map_id}")
    print(f"site.yaml: {site_path}")
    print(f"waypoints.yaml: {waypoints_path}")
    print("-" * 88)
    print(format_check(checks))
    failed = [check for check in checks if not check.passed]
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
