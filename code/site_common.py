#!/usr/bin/env python3
"""Week4 公共常量与几何/文件工具。"""

from pathlib import Path
import math

import yaml


WEEK4_ROOT = Path(__file__).resolve().parents[1]
CODE_DIR = WEEK4_ROOT / "code"
DEFAULT_MAP_ID = "site_a"


def load_yaml(path):
    """用 yaml.safe_load 读取 YAML 文件。"""
    with open(path, "r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


class IndentDumper(yaml.SafeDumper):
    """让列表项相对列表键缩进两个空格，便于阅读。"""

    def increase_indent(self, flow=False, indentless=False):
        return super().increase_indent(flow, False)


def dump_yaml(path, data):
    """写回 YAML，保持字段书写顺序。"""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        yaml.dump(
            data,
            handle,
            Dumper=IndentDumper,
            allow_unicode=True,
            sort_keys=False,
        )


def wrap_angle_deg(angle):
    """把角度按整圈折算到 [-180, 180)。"""
    return (angle + 180.0) % 360.0 - 180.0


def device_direction_deg(point, device):
    """设备坐标减停车点坐标，返回方向角（度）。"""
    dx = float(device["x"]) - float(point["x"])
    dy = float(device["y"]) - float(point["y"])
    return math.degrees(math.atan2(dy, dx))


def yaw_quaternion(yaw_deg):
    """纯偏航四元数 (x, y, z, w)。"""
    theta = math.radians(yaw_deg)
    return {
        "x": 0.0,
        "y": 0.0,
        "z": math.sin(theta / 2.0),
        "w": math.cos(theta / 2.0),
    }


def quaternion_yaw_deg(orientation):
    """由纯偏航四元数读回角度：theta = 2 * atan2(z, w)。"""
    return math.degrees(2.0 * math.atan2(orientation["z"], orientation["w"]))


def point_inside_bounds(point, bounds):
    """闭区间判断。"""
    return (
        bounds["xmin"] <= point["x"] <= bounds["xmax"]
        and bounds["ymin"] <= point["y"] <= bounds["ymax"]
    )


def fmt(value, digits=4):
    return f"{value:.{digits}f}"
