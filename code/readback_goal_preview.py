#!/usr/bin/env python3
"""任务 3：读回 goal_preview.json，复核位置/四元数并画方向对照图。"""

import argparse
import json
import math
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Arc, FancyArrowPatch, Rectangle
import matplotlib.patheffects as path_effects

from site_common import (
    CODE_DIR,
    DEFAULT_MAP_ID,
    device_direction_deg,
    fmt,
    load_yaml,
    point_inside_bounds,
    quaternion_yaw_deg,
    wrap_angle_deg,
)


matplotlib.rcParams["font.sans-serif"] = [
    "Noto Sans CJK JP",
    "Noto Sans CJK SC",
    "DejaVu Sans",
]
matplotlib.rcParams["axes.unicode_minus"] = False

COLORS = {
    "bound": "#1f5fa8",
    "bound_fill": "#e8f1fb",
    "point": "#0b6b3a",
    "device": "#c44e00",
    "yaw": "#7b2cbf",
    "wrong": "#c1121f",
    "axis": "#555555",
    "text": "#1b1b1b",
    "ok": "#1b7f3a",
}


def arrow(ax, start, end, color, lw=2.0, linestyle="-", mutation_scale=16, zorder=4):
    patch = FancyArrowPatch(
        start,
        end,
        arrowstyle="-|>",
        mutation_scale=mutation_scale,
        linewidth=lw,
        linestyle=linestyle,
        color=color,
        shrinkA=0,
        shrinkB=0,
        zorder=zorder,
    )
    ax.add_patch(patch)
    return patch


def _require_number(value, label):
    if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(float(value)):
        raise ValueError(f"{label} 必须是有限数值")
    return float(value)


def parse_goal(path):
    with open(path, "r", encoding="utf-8") as handle:
        goal = json.load(handle)
    for key in ["name", "frame_id", "position", "orientation"]:
        if key not in goal:
            raise ValueError(f"目标文件缺少顶层字段: {key}")
    for group, keys in [("position", ["x", "y", "z"]), ("orientation", ["x", "y", "z", "w"])]:
        if not isinstance(goal[group], dict):
            raise ValueError(f"{group} 必须是映射")
        missing = [key for key in keys if key not in goal[group]]
        if missing:
            raise ValueError(f"{group} 缺少字段: {', '.join(missing)}")
    return goal


def draw_goal_figure(goal, goal_path, site, waypoints):
    point = waypoints["points"][0]
    device = site["device"]
    bounds = site["bounds"]

    px, py = float(point["x"]), float(point["y"])
    dx_, dy_ = float(device["x"]), float(device["y"])
    read_yaw = quaternion_yaw_deg(goal["orientation"])
    dev_yaw = device_direction_deg(point, device)
    diff = wrap_angle_deg(read_yaw - dev_yaw)
    pos = goal["position"]
    position_legal = point_inside_bounds(pos, bounds)
    correct = abs(diff) < 1e-6

    fig = plt.figure(figsize=(13.6, 7.4), dpi=150)
    fig.canvas.manager.set_window_title(f"Week4 读回：{Path(goal_path).name}")
    grid = fig.add_gridspec(1, 2, width_ratios=[1.28, 1.0], wspace=0.16)
    ax = fig.add_subplot(grid[0, 0])
    info = fig.add_subplot(grid[0, 1])
    ax.set_facecolor("#fcfcfc")

    xmin, xmax = bounds["xmin"], bounds["xmax"]
    ymin, ymax = bounds["ymin"], bounds["ymax"]
    ax.add_patch(
        Rectangle(
            (xmin, ymin),
            xmax - xmin,
            ymax - ymin,
            linewidth=1.8,
            edgecolor=COLORS["bound"],
            facecolor=COLORS["bound_fill"],
            zorder=1,
        )
    )
    ax.text(
        (xmin + xmax) / 2,
        ymax - 0.25,
        f"停车区 {xmax - xmin:.1f} m × {ymax - ymin:.1f} m",
        ha="center",
        va="top",
        fontsize=10.5,
        color=COLORS["bound"],
        weight="bold",
        zorder=5,
    )

    # 设备方向：从停车点指向设备。
    arrow(
        ax,
        (px, py),
        (dx_, dy_),
        COLORS["device"],
        lw=1.8,
        linestyle=(0, (6, 4)),
        mutation_scale=15,
        zorder=3,
    )

    # 正确朝向参考线（错误副本才画）。
    if not correct:
        ref_len = 2.35
        arrow(
            ax,
            (px, py),
            (px + ref_len * math.cos(math.radians(dev_yaw)), py + ref_len * math.sin(math.radians(dev_yaw))),
            COLORS["ok"],
            lw=1.6,
            linestyle=(0, (2, 3)),
            mutation_scale=13,
            zorder=4,
        )

    # 文件中的车头方向。
    car_color = COLORS["yaw"] if correct else COLORS["wrong"]
    car_len = 2.0
    arrow(
        ax,
        (px, py),
        (px + car_len * math.cos(math.radians(read_yaw)), py + car_len * math.sin(math.radians(read_yaw))),
        car_color,
        lw=2.6,
        mutation_scale=18,
        zorder=5,
    )

    # +x 基准
    arrow(
        ax,
        (px, py),
        (px + 1.15, py),
        COLORS["axis"],
        lw=1.1,
        linestyle=(0, (2, 3)),
        mutation_scale=12,
        zorder=3,
    )

    # 从 +x 到读回 yaw 的角度弧。
    if abs(read_yaw) < 180.0:
        ax.add_patch(
            Arc(
                (px, py),
                1.6,
                1.6,
                theta1=0.0,
                theta2=read_yaw,
                color=COLORS["yaw"] if correct else COLORS["wrong"],
                lw=1.7,
                zorder=4,
            )
        )

    # 读回方向与设备方向的差值弧，用来直观显示偏向。
    if not correct:
        if diff > 0:
            theta1, theta2 = dev_yaw, dev_yaw + diff
        else:
            theta1, theta2 = dev_yaw + diff, dev_yaw
        ax.add_patch(
            Arc(
                (px, py),
                2.55,
                2.55,
                theta1=theta1,
                theta2=theta2,
                color=COLORS["wrong"],
                lw=2.2,
                zorder=4,
            )
        )
        mid = math.radians(dev_yaw + diff / 2.0)
        ax.text(
            px + 1.55 * math.cos(mid),
            py + 1.55 * math.sin(mid),
            f"Δ = {diff:+.4f}°",
            fontsize=10.5,
            color=COLORS["wrong"],
            ha="left",
            va="bottom",
            bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.94),
            zorder=7,
        )

    # 点和设备标签。
    ax.plot(px, py, marker="o", ms=9, color="white", markeredgecolor=COLORS["point"], markeredgewidth=2.0, zorder=8)
    ax.plot(dx_, dy_, marker="s", ms=9, color=COLORS["device"], markeredgecolor="white", zorder=8)
    ax.annotate(
        f"停车点 {point['name']}\n({px:.2f}, {py:.2f}) m",
        xy=(px, py),
        xytext=(px - 0.20, py - 0.62),
        ha="center",
        va="top",
        fontsize=9.5,
        color=COLORS["point"],
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=COLORS["point"], alpha=0.94, lw=0.7),
        arrowprops=dict(arrowstyle="-", color=COLORS["point"], lw=0.8),
        zorder=9,
    )
    ax.annotate(
        f"设备 D\n({dx_:.2f}, {dy_:.2f}) m",
        xy=(dx_, dy_),
        xytext=(dx_ - 0.16, dy_ + 0.55),
        ha="center",
        va="bottom",
        fontsize=9.5,
        color=COLORS["device"],
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=COLORS["device"], alpha=0.94, lw=0.7),
        arrowprops=dict(arrowstyle="-", color=COLORS["device"], lw=0.8),
        zorder=9,
    )

    # 图例。
    handles = [
        Line2D([0], [0], color=COLORS["device"], lw=1.6, ls="--", label="设备方向"),
        Line2D(
            [0],
            [0],
            color=car_color,
            lw=2.2,
            label="车头（读回）" if correct else "车头（错误副本）",
        ),
        Line2D([0], [0], color=COLORS["axis"], lw=1.0, ls=":", label="+x 基准"),
    ]
    if not correct:
        handles.insert(2, Line2D([0], [0], color=COLORS["ok"], lw=1.4, ls=":", label="正确朝向（site_a yaw）"))
    ax.legend(handles=handles, loc="upper left", fontsize=8.5, framealpha=0.94)

    ax.set_xlim(xmin - 0.35, xmax + 0.35)
    ax.set_ylim(ymin - 0.35, ymax + 0.35)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xticks(range(int(xmin), int(xmax) + 1))
    ax.set_yticks(range(int(ymin), int(ymax) + 1))
    ax.set_xlabel("x / m", fontsize=10.5)
    ax.set_ylabel("y / m", fontsize=10.5)
    ax.grid(True, linestyle=":", linewidth=0.65, color="#b8b8b8", alpha=0.55, zorder=0)
    ax.set_title("场地俯视图：车头方向与设备方向", fontsize=13, pad=10)

    # 右侧读回结果。
    info.axis("off")
    q = goal["orientation"]
    norm = math.sqrt(sum(float(q[key]) ** 2 for key in ["x", "y", "z", "w"]))
    info.text(
        0.02,
        0.96,
        "位置\n"
        f"  x = {float(pos['x']):.6f} m\n"
        f"  y = {float(pos['y']):.6f} m\n"
        f"  z = {float(pos['z']):.6f} m\n"
        f"  位于停车区闭区间内: {'是' if position_legal else '否'}\n\n"
        "姿态四元数 (x, y, z, w)\n"
        f"  x = {float(q['x']):.6f}\n"
        f"  y = {float(q['y']):.6f}\n"
        f"  z = {float(q['z']):.6f}\n"
        f"  w = {float(q['w']):.6f}\n"
        f"  |q| = {norm:.6f}\n\n"
        "偏航角读回\n"
        f"  θ_read = 2·atan2(z, w)\n"
        f"         = 2·atan2({float(q['z']):.6f}, {float(q['w']):.6f})\n"
        f"         = {math.radians(read_yaw):.6f} rad\n"
        f"         = {read_yaw:.4f}°\n\n"
        "设备方向\n"
        f"  θ_dev = atan2(4.5 - 1.5, 6.0 - 2.0)\n"
        f"        = {dev_yaw:.4f}°\n\n"
        "整圈折算后的角差\n"
        f"  Δθ = wrap(θ_read - θ_dev)\n"
        f"     = {diff:+.4f}°",
        transform=info.transAxes,
        ha="left",
        va="top",
        fontsize=10.5,
        color=COLORS["text"],
        linespacing=1.38,
    )
    verdict = "方向一致，角差为 0" if correct else f"检测到朝向偏差 {diff:+.4f}°"
    verdict_color = COLORS["text"]
    info.text(
        0.02,
        0.035,
        verdict,
        transform=info.transAxes,
        ha="left",
        va="bottom",
        fontsize=11.5,
        color=verdict_color,
        fontweight="bold",
        bbox=dict(
            boxstyle="round,pad=0.45",
            fc="white",
            ec=verdict_color,
            lw=1.2,
        ),
    )

    title = "目标位姿读回与方向对照"
    if not correct:
        title += "（错误朝向副本）"
    fig.suptitle(title, fontsize=15, y=0.99)


def main():
    parser = argparse.ArgumentParser(description="读回 goal_preview.json 并复核方向")
    parser.add_argument("--map-id", default=DEFAULT_MAP_ID)
    parser.add_argument("--goal", default=None, help="目标 JSON，默认 code/<map-id>/goal_preview.json")
    parser.add_argument("--no-show", action="store_true", help="只打印结果，不打开 Matplotlib 窗口")
    args = parser.parse_args()

    goal_path = Path(args.goal) if args.goal else CODE_DIR / args.map_id / "goal_preview.json"

    site = load_yaml(CODE_DIR / args.map_id / "site.yaml")
    waypoints = load_yaml(CODE_DIR / args.map_id / "waypoints.yaml")
    goal = parse_goal(goal_path)
    point = waypoints["points"][0]
    device = site["device"]

    # 位置、四元数的基本读回校验。
    pos = goal["position"]
    q = goal["orientation"]
    px = _require_number(pos["x"], "position.x")
    py = _require_number(pos["y"], "position.y")
    pz = _require_number(pos["z"], "position.z")
    for key in ["x", "y", "z", "w"]:
        _require_number(q[key], f"orientation.{key}")
    norm = math.sqrt(sum(float(q[key]) ** 2 for key in ["x", "y", "z", "w"]))

    read_yaw = quaternion_yaw_deg(q)
    dev_yaw = device_direction_deg(point, device)
    diff = wrap_angle_deg(read_yaw - dev_yaw)
    config_yaw = float(point["yaw"])
    diff_to_config = wrap_angle_deg(read_yaw - config_yaw)
    legal = point_inside_bounds(pos, site["bounds"])

    print(f"目标文件: {goal_path}")
    print(f"name: {goal['name']}, frame_id: {goal['frame_id']}")
    print(f"position: ({px}, {py}, {pz}) m")
    print(
        "orientation: "
        f"({float(q['x'])}, {float(q['y'])}, {float(q['z'])}, {float(q['w'])})"
    )
    print(f"|q| = {norm:.12f}")
    print(f"θ_read = 2*atan2(z, w) = {math.radians(read_yaw):.12f} rad = {read_yaw:.12f}°")
    print(f"θ_dev = {dev_yaw:.12f}°")
    print(f"θ_config = {config_yaw:.12f}°")
    print(f"wrap(θ_read - θ_dev) = {diff:+.12f}°")
    print(f"wrap(θ_read - θ_config) = {diff_to_config:+.12f}°")
    print(f"位置在停车区闭区间内: {legal}")
    print(f"整圈折算自检: wrap(370°)={wrap_angle_deg(370.0):+.4f}°, "
          f"wrap(-370°)={wrap_angle_deg(-370.0):+.4f}°, "
          f"wrap(720°)={wrap_angle_deg(720.0):+.4f}°")
    print(f"判定: {'方向一致' if abs(diff) < 1e-6 and legal else '位置合法，检测到朝向偏差' if legal else '位置不合法'}")

    if not args.no_show:
        draw_goal_figure(goal, goal_path, site, waypoints)
        plt.show()


if __name__ == "__main__":
    main()
