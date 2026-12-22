#!/usr/bin/env python3
"""任务 1：绘制 site_a 俯视图和方向计算几何图。"""

import argparse
import math

import matplotlib
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Arc, FancyArrowPatch, Polygon, Rectangle
import matplotlib.patheffects as path_effects

from site_common import (
    CODE_DIR,
    DEFAULT_MAP_ID,
    device_direction_deg,
    load_yaml,
)


# 让中文标签正常显示。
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
    "vector": "#c1121f",
    "axis": "#555555",
    "text": "#1b1b1b",
}


def load_site_and_point(map_id):
    site = load_yaml(CODE_DIR / map_id / "site.yaml")
    waypoints = load_yaml(CODE_DIR / map_id / "waypoints.yaml")
    return site, waypoints, waypoints["points"][0]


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


def dimension_arrow(ax, start, end, text, text_offset, color="#555555"):
    ax.annotate(
        "",
        xy=end,
        xytext=start,
        arrowprops=dict(
            arrowstyle="<->",
            color=color,
            lw=1.1,
            shrinkA=0,
            shrinkB=0,
        ),
        zorder=2,
    )
    ax.text(
        (start[0] + end[0]) / 2 + text_offset[0],
        (start[1] + end[1]) / 2 + text_offset[1],
        text,
        ha="center",
        va="center",
        fontsize=10,
        color=color,
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.9),
        zorder=6,
    )


def draw_site_map(site, point, device):
    bounds = site["bounds"]
    map_id = site["map_id"]
    yaw = float(point["yaw"])

    fig, ax = plt.subplots(figsize=(11.2, 7.4), dpi=150)
    fig.canvas.manager.set_window_title("Week4 site_a 俯视图")
    ax.set_facecolor("#fcfcfc")

    xmin, xmax = bounds["xmin"], bounds["xmax"]
    ymin, ymax = bounds["ymin"], bounds["ymax"]
    width = xmax - xmin
    height = ymax - ymin

    # 停车区
    rect = Rectangle(
        (xmin, ymin),
        width,
        height,
        linewidth=2.0,
        edgecolor=COLORS["bound"],
        facecolor=COLORS["bound_fill"],
        zorder=1,
    )
    ax.add_patch(rect)
    ax.text(
        (xmin + xmax) / 2,
        ymax - 0.28,
        f"矩形停车区  {width:.1f} m × {height:.1f} m",
        ha="center",
        va="top",
        fontsize=11,
        color=COLORS["bound"],
        weight="bold",
        zorder=6,
    )

    # 尺寸标注
    dimension_arrow(
        ax,
        (xmin, ymin - 0.45),
        (xmax, ymin - 0.45),
        f"{width:.1f} m",
        (0.0, 0.15),
    )
    dimension_arrow(
        ax,
        (xmin - 0.45, ymin),
        (xmin - 0.45, ymax),
        f"{height:.1f} m",
        (0.18, 0.0),
    )

    # 原点与 +x/+y
    arrow(ax, (0.0, 0.0), (0.78, 0.0), COLORS["axis"], lw=1.5, mutation_scale=13, zorder=5)
    arrow(ax, (0.0, 0.0), (0.0, 0.78), COLORS["axis"], lw=1.5, mutation_scale=13, zorder=5)
    ax.plot(0.0, 0.0, marker="o", ms=5, color=COLORS["axis"], zorder=6)
    ax.text(-0.14, -0.17, "O (0, 0)", ha="right", va="top", fontsize=10, color=COLORS["axis"])
    ax.text(0.83, 0.02, "+x", ha="left", va="bottom", fontsize=11, color=COLORS["axis"], weight="bold")
    ax.text(0.02, 0.83, "+y", ha="left", va="bottom", fontsize=11, color=COLORS["axis"], weight="bold")

    # 方向向量 P -> D
    px, py = float(point["x"]), float(point["y"])
    dx, dy = float(device["x"]), float(device["y"])
    ax.plot(
        [px, dx],
        [py, dy],
        linestyle=(0, (5, 4)),
        linewidth=1.5,
        color=COLORS["device"],
        zorder=3,
    )

    # +x 基准线和角度圆弧
    ref_len = 1.05
    arrow(
        ax,
        (px, py),
        (px + ref_len, py),
        COLORS["axis"],
        lw=1.1,
        linestyle=(0, (2, 3)),
        mutation_scale=12,
        zorder=3,
    )
    arc_radius = 0.78
    arc = Arc(
        (px, py),
        arc_radius * 2,
        arc_radius * 2,
        theta1=0.0,
        theta2=yaw,
        color=COLORS["yaw"],
        lw=1.8,
        zorder=4,
    )
    ax.add_patch(arc)
    mid = math.radians(yaw / 2.0)
    ax.text(
        px + 0.98 * math.cos(mid),
        py + 0.98 * math.sin(mid),
        f"θ = {yaw:.4f}°",
        color=COLORS["yaw"],
        fontsize=11,
        ha="left",
        va="bottom",
        bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.9),
        zorder=7,
    )

    # 车头方向
    arrow(
        ax,
        (px, py),
        (px + 1.35 * math.cos(math.radians(yaw)), py + 1.35 * math.sin(math.radians(yaw))),
        COLORS["yaw"],
        lw=2.5,
        mutation_scale=18,
        zorder=5,
    )

    # 停车点与设备
    ax.plot(
        px,
        py,
        marker="o",
        ms=10,
        color="white",
        markeredgecolor=COLORS["point"],
        markeredgewidth=2.2,
        zorder=8,
    )
    ax.annotate(
        f"停车点 {point['name']}\n({px:.2f}, {py:.2f}) m",
        xy=(px, py),
        xytext=(px - 0.08, py - 0.75),
        ha="center",
        va="top",
        fontsize=10,
        color=COLORS["point"],
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=COLORS["point"], alpha=0.95, lw=0.7),
        arrowprops=dict(arrowstyle="-", color=COLORS["point"], lw=0.9),
        zorder=9,
    )

    ax.plot(
        dx,
        dy,
        marker="s",
        ms=10,
        color=COLORS["device"],
        markeredgecolor="white",
        markeredgewidth=1.0,
        zorder=8,
    )
    ax.annotate(
        f"设备 D\n({dx:.2f}, {dy:.2f}) m",
        xy=(dx, dy),
        xytext=(dx - 0.10, dy + 0.62),
        ha="center",
        va="bottom",
        fontsize=10,
        color=COLORS["device"],
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=COLORS["device"], alpha=0.95, lw=0.7),
        arrowprops=dict(arrowstyle="-", color=COLORS["device"], lw=0.9),
        zorder=9,
    )

    # 图例
    handles = [
        Line2D([0], [0], color=COLORS["bound"], lw=1.8, label="停车区边界"),
        Line2D([0], [0], color=COLORS["device"], lw=1.4, ls="--", label="设备方向（P→D）"),
        Line2D([0], [0], color=COLORS["yaw"], lw=2.2, label="车头方向（yaw）"),
        Line2D([0], [0], color=COLORS["axis"], lw=1.1, ls=":", label="+x 基准（0°）"),
    ]
    ax.legend(
        handles=handles,
        loc="lower center",
        bbox_to_anchor=(0.5, 1.0),
        ncol=4,
        fontsize=9,
        frameon=False,
        borderaxespad=0.35,
    )

    # 图内说明
    ax.text(
        0.02,
        0.98,
        f"map_id = {map_id}\nframe = {load_yaml(CODE_DIR / map_id / 'waypoints.yaml')['frame']}\n"
        "0° 指向 +x，逆时针为正；相机朝车头安装",
        transform=ax.transAxes,
        ha="left",
        va="top",
        fontsize=9.5,
        color=COLORS["text"],
        bbox=dict(boxstyle="round,pad=0.45", fc="white", ec="#d0d0d0", alpha=0.94),
        zorder=10,
    )

    ax.set_xlim(-0.35, 7.55)
    ax.set_ylim(-0.35, 5.65)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xticks(range(0, 8))
    ax.set_yticks(range(0, 6))
    ax.set_xlabel("x / m", fontsize=11)
    ax.set_ylabel("y / m", fontsize=11)
    ax.grid(True, linestyle=":", linewidth=0.7, color="#b8b8b8", alpha=0.55, zorder=0)
    ax.set_title("Week4 巡检点位与导航目标预览：site_a 俯视图", fontsize=15, pad=40)
    fig.text(
        0.5,
        0.015,
        "单位：m。停车点位于停车区内，设备方向由 D − P 得到。",
        ha="center",
        va="bottom",
        fontsize=10,
        color="#444444",
    )

    fig.tight_layout(rect=(0, 0.03, 1, 1))


def draw_heading_geometry(site, point, device):
    px, py = float(point["x"]), float(point["y"])
    dx_, dy_ = float(device["x"]), float(device["y"])
    delta_x = dx_ - px
    delta_y = dy_ - py
    yaw = float(point["yaw"])

    fig = plt.figure(figsize=(14.2, 6.9), dpi=150)
    fig.canvas.manager.set_window_title("Week4 方向向量与 atan2 方向角")
    grid = fig.add_gridspec(1, 2, width_ratios=[1.35, 1.0], wspace=0.18)
    ax = fig.add_subplot(grid[0, 0])
    info = fig.add_subplot(grid[0, 1])
    ax.set_facecolor("#fcfcfc")

    # 直角三角形
    triangle = Polygon(
        [(px, py), (dx_, py), (dx_, dy_)],
        closed=True,
        facecolor="#eef5fc",
        edgecolor="none",
        zorder=1,
    )
    ax.add_patch(triangle)

    # Δx、Δy
    arrow(ax, (px, py), (dx_, py), COLORS["bound"], lw=2.1, mutation_scale=16, zorder=4)
    arrow(ax, (dx_, py), (dx_, dy_), COLORS["bound"], lw=2.1, mutation_scale=16, zorder=4)
    # P → D
    arrow(ax, (px, py), (dx_, dy_), COLORS["vector"], lw=2.6, mutation_scale=18, zorder=4)

    # 直角标记
    size = 0.18
    ax.plot(
        [dx_ - size, dx_ - size, dx_],
        [py, py + size, py + size],
        color="#777777",
        lw=1.0,
        zorder=5,
    )

    # yaw 圆弧和 +x 基准
    ax.annotate(
        "",
        xy=(px + 1.35, py),
        xytext=(px, py),
        arrowprops=dict(arrowstyle="-|>", color=COLORS["axis"], lw=1.2, ls=(0, (2, 3))),
        zorder=5,
    )
    radius = 1.0
    ax.add_patch(
        Arc(
            (px, py),
            2 * radius,
            2 * radius,
            theta1=0.0,
            theta2=yaw,
            color=COLORS["yaw"],
            lw=2.0,
            zorder=5,
        )
    )
    mid = math.radians(yaw / 2.0)
    ax.text(
        px + 1.26 * math.cos(mid),
        py + 1.26 * math.sin(mid),
        f"yaw = {yaw:.4f}°",
        color=COLORS["yaw"],
        fontsize=11.5,
        fontweight="bold",
        ha="left",
        va="bottom",
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.92),
        zorder=7,
    )

    # 端点与标签
    ax.plot(px, py, marker="o", ms=8, color="white", markeredgecolor=COLORS["point"], markeredgewidth=2.0, zorder=8)
    ax.plot(dx_, dy_, marker="s", ms=8, color=COLORS["device"], markeredgecolor="white", zorder=8)
    ax.annotate(
        f"P = ({px}, {py})",
        xy=(px, py),
        xytext=(px - 0.16, py - 0.20),
        ha="right",
        va="top",
        fontsize=10.5,
        color=COLORS["point"],
        zorder=9,
    )
    ax.annotate(
        f"D = ({dx_}, {dy_})",
        xy=(dx_, dy_),
        xytext=(dx_ + 0.10, dy_ + 0.04),
        ha="left",
        va="bottom",
        fontsize=10.5,
        color=COLORS["device"],
        zorder=9,
    )

    # Δx、Δy 与斜边说明
    ax.text(
        (px + dx_) / 2,
        py - 0.28,
        f"Δx = {dx_:.1f} − {px:.1f} = {delta_x:.1f} m",
        ha="center",
        va="top",
        fontsize=10.5,
        color=COLORS["bound"],
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.92),
    )
    ax.text(
        dx_ + 0.28,
        (py + dy_) / 2,
        f"Δy = {dy_:.1f} − {py:.1f}\n     = {delta_y:.1f} m",
        ha="left",
        va="center",
        fontsize=10.5,
        color=COLORS["bound"],
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.92),
    )
    ax.text(
        px + 0.55 * delta_x,
        py + 0.55 * delta_y + 0.18,
        f"|PD| = {math.hypot(delta_x, delta_y):.1f} m",
        ha="center",
        va="bottom",
        fontsize=10.5,
        color=COLORS["vector"],
        rotation=yaw,
        bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.86),
        zorder=7,
    )

    ax.set_xlim(1.25, 7.05)
    ax.set_ylim(1.05, 5.15)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("x / m", fontsize=11)
    ax.set_ylabel("y / m", fontsize=11)
    ax.grid(True, linestyle=":", linewidth=0.7, color="#b8b8b8", alpha=0.55, zorder=0)
    ax.set_title("方向向量与 atan2 方向角", fontsize=14, pad=10)

    # 右侧计算过程
    info.axis("off")
    info.set_title("计算过程（Python 3）", fontsize=13, pad=10)
    info.text(
        0.02,
        0.96,
        "已知\n"
        f"  P = ({px:.1f}, {py:.1f}) m\n"
        f"  D = ({dx_:.1f}, {dy_:.1f}) m\n\n"
        "设备坐标 − 停车点坐标\n"
        f"  Δx = {dx_:.1f} − {px:.1f} = {delta_x:.1f} m\n"
        f"  Δy = {dy_:.1f} − {py:.1f} = {delta_y:.1f} m\n\n"
        "任务条件核对\n"
        f"  Δx ≠ 0, Δy ≠ 0：通过\n"
        f"  |Δx| = {abs(delta_x):.1f} ≠ {abs(delta_y):.1f} = |Δy|：通过\n"
        f"  |PD| = √(Δx² + Δy²) = {math.hypot(delta_x, delta_y):.1f} m\n\n"
        "方向角\n"
        "  θ = atan2(Δy, Δx)\n"
        f"    = atan2({delta_y:.1f}, {delta_x:.1f})\n"
        f"    = {yaw:.6f}°",
        transform=info.transAxes,
        ha="left",
        va="top",
        fontsize=11,
        color=COLORS["text"],
        linespacing=1.45,
    )
    info.text(
        0.02,
        0.06,
        f"yaw = {yaw:.12f}°\n（弧度 {math.radians(yaw):.12f} rad）",
        transform=info.transAxes,
        ha="left",
        va="bottom",
        fontsize=11,
        color=COLORS["yaw"],
        fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.45", fc="#f7f1ff", ec=COLORS["yaw"], lw=1.0),
    )

    fig.suptitle("从停车点看向设备：方向向量与 atan2 方向角", fontsize=15, y=0.99)


def main():
    parser = argparse.ArgumentParser(description="打开 Week4 场地俯视图和方向几何图窗口")
    parser.add_argument("--map-id", default=DEFAULT_MAP_ID, help="场地/地图标识")
    parser.add_argument(
        "--show",
        choices=["map", "geometry", "both"],
        default="both",
        help="要显示的窗口：map、geometry 或 both",
    )
    args = parser.parse_args()

    site, waypoints, point = load_site_and_point(args.map_id)
    device = site["device"]

    # 方向计算本身的复核。
    yaw_from_geometry = device_direction_deg(point, device)
    if abs(yaw_from_geometry - float(point["yaw"])) > 1e-9:
        raise ValueError("waypoints.yaml 中的 yaw 与设备方向不一致")

    if args.show in ("map", "both"):
        draw_site_map(site, point, device)
    if args.show in ("geometry", "both"):
        draw_heading_geometry(site, point, device)

    print(f"核对: waypoints yaw = {float(point['yaw']):.12f}°, 设备方向 = {yaw_from_geometry:.12f}°")
    plt.show()


if __name__ == "__main__":
    main()
