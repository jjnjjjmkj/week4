#!/usr/bin/env python3
"""任务 3 调整记录：比较错误朝向副本偏移 5° 与 20° 时的读回结果。"""

import math

import matplotlib
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Arc, FancyArrowPatch, Rectangle

from site_common import (
    CODE_DIR,
    device_direction_deg,
    load_yaml,
    point_inside_bounds,
    quaternion_yaw_deg,
    wrap_angle_deg,
)
from readback_goal_preview import COLORS, parse_goal


matplotlib.rcParams["font.sans-serif"] = [
    "Noto Sans CJK JP",
    "Noto Sans CJK SC",
    "DejaVu Sans",
]
matplotlib.rcParams["axes.unicode_minus"] = False


def arrow(ax, start, end, color, lw=2.0, linestyle="-", mutation_scale=16, zorder=4):
    ax.add_patch(
        FancyArrowPatch(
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
    )


def draw_panel(ax, site, point, device, goal, title, summary):
    bounds = site["bounds"]
    px, py = float(point["x"]), float(point["y"])
    dx_, dy_ = float(device["x"]), float(device["y"])
    read_yaw = quaternion_yaw_deg(goal["orientation"])
    dev_yaw = device_direction_deg(point, device)
    diff = wrap_angle_deg(read_yaw - dev_yaw)

    ax.add_patch(
        Rectangle(
            (bounds["xmin"], bounds["ymin"]),
            bounds["xmax"] - bounds["xmin"],
            bounds["ymax"] - bounds["ymin"],
            linewidth=1.5,
            edgecolor=COLORS["bound"],
            facecolor=COLORS["bound_fill"],
            zorder=1,
        )
    )
    arrow(ax, (px, py), (dx_, dy_), COLORS["device"], lw=1.6, linestyle=(0, (6, 4)), mutation_scale=14, zorder=3)
    arrow(ax, (px, py), (px + 1.35, py), COLORS["axis"], lw=1.0, linestyle=(0, (2, 3)), mutation_scale=11, zorder=2)
    arrow(
        ax,
        (px, py),
        (px + 1.9 * math.cos(math.radians(read_yaw)), py + 1.9 * math.sin(math.radians(read_yaw))),
        COLORS["wrong"],
        lw=2.5,
        mutation_scale=17,
        zorder=5,
    )
    if diff >= 0:
        theta1, theta2 = dev_yaw, dev_yaw + diff
    else:
        theta1, theta2 = dev_yaw + diff, dev_yaw
    ax.add_patch(
        Arc(
            (px, py),
            2.3,
            2.3,
            theta1=theta1,
            theta2=theta2,
            color=COLORS["wrong"],
            lw=2.0,
            zorder=4,
        )
    )
    mid = math.radians(dev_yaw + diff / 2.0)
    ax.text(
        px + 1.45 * math.cos(mid),
        py + 1.45 * math.sin(mid),
        f"Δ = {diff:+.4f}°",
        fontsize=10,
        color=COLORS["wrong"],
        ha="left",
        va="bottom",
        bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="none", alpha=0.94),
        zorder=7,
    )
    ax.plot(px, py, marker="o", ms=8, color="white", markeredgecolor=COLORS["point"], markeredgewidth=1.8, zorder=8)
    ax.plot(dx_, dy_, marker="s", ms=8, color=COLORS["device"], markeredgecolor="white", zorder=8)
    ax.text(px - 0.15, py - 0.18, f"P1 ({px:.1f}, {py:.1f})", ha="right", va="top", fontsize=9, color=COLORS["point"])
    ax.text(dx_ - 0.10, dy_ + 0.18, f"D ({dx_:.1f}, {dy_:.1f})", ha="center", va="bottom", fontsize=9, color=COLORS["device"])
    ax.set_xlim(bounds["xmin"] - 0.25, bounds["xmax"] + 0.25)
    ax.set_ylim(bounds["ymin"] - 0.25, bounds["ymax"] + 0.25)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xticks(range(int(bounds["xmin"]), int(bounds["xmax"]) + 1))
    ax.set_yticks(range(int(bounds["ymin"]), int(bounds["ymax"]) + 1))
    ax.set_xlabel("x / m", fontsize=9.5)
    ax.set_ylabel("y / m", fontsize=9.5)
    ax.grid(True, linestyle=":", linewidth=0.6, color="#b8b8b8", alpha=0.55, zorder=0)
    ax.set_title(title, fontsize=12, pad=8)
    ax.text(
        0.02,
        0.98,
        summary,
        transform=ax.transAxes,
        ha="left",
        va="top",
        fontsize=9.5,
        color="#222222",
        bbox=dict(boxstyle="round,pad=0.35", fc="white", ec="#cccccc", alpha=0.95),
        zorder=10,
    )
    handles = [
        Line2D([0], [0], color=COLORS["device"], lw=1.4, ls="--", label="设备方向"),
        Line2D([0], [0], color=COLORS["wrong"], lw=2.0, label="车头（错误副本）"),
        Line2D([0], [0], color=COLORS["axis"], lw=1.0, ls=":", label="+x 基准"),
    ]
    ax.legend(handles=handles, loc="lower right", fontsize=8, framealpha=0.94)


def main():
    site = load_yaml(CODE_DIR / "site_a" / "site.yaml")
    waypoints = load_yaml(CODE_DIR / "site_a" / "waypoints.yaml")
    point = waypoints["points"][0]
    device = site["device"]

    paths = [
        (CODE_DIR / "site_a" / "goal_preview_wrong_yaw_5deg.json", "复测前：错误朝向偏移 5°"),
        (CODE_DIR / "site_a" / "goal_preview_wrong_yaw.json", "复测后：错误朝向偏移 20°"),
    ]
    goals = [(parse_goal(path), path, title) for path, title in paths]

    fig, axes = plt.subplots(1, 2, figsize=(13.2, 6.4), dpi=150)
    fig.canvas.manager.set_window_title("Week4 调整前后的错误朝向读回对比")
    for ax, (goal, path, title) in zip(axes, goals):
        read_yaw = quaternion_yaw_deg(goal["orientation"])
        dev_yaw = device_direction_deg(point, device)
        diff = wrap_angle_deg(read_yaw - dev_yaw)
        legal = point_inside_bounds(goal["position"], site["bounds"])
        summary = (
            f"θ_read = {read_yaw:.4f}°\n"
            f"θ_dev  = {dev_yaw:.4f}°\n"
            f"Δθ     = {diff:+.4f}°\n"
            f"位置合法: {'是' if legal else '否'}"
        )
        draw_panel(ax, site, point, device, goal, title, summary)

    fig.suptitle("调整记录：错误朝向副本的偏转量由 5° 改为 20°", fontsize=15, y=0.99)
    fig.text(
        0.5,
        0.02,
        "两次副本都保持位置 (2.0, 1.5, 0.0) m 不变；只改变四元数。读回脚本都能按整圈折算报出角差。",
        ha="center",
        va="bottom",
        fontsize=10,
        color="#444444",
    )
    fig.tight_layout(rect=(0, 0.06, 1, 0.94))
    plt.show()


if __name__ == "__main__":
    main()
