#!/usr/bin/env python3
"""任务 2：运行三个用例并生成逐项检查记录。"""

from pathlib import Path

from site_common import CODE_DIR, DEFAULT_MAP_ID, WEEK4_ROOT
from validate_site import format_check, validate_files


CASES = [
    {
        "key": "original",
        "title": "原配置",
        "waypoints": CODE_DIR / DEFAULT_MAP_ID / "waypoints.yaml",
        "result": "合法，保留给任务 3 使用",
        "fix": "无需修改",
    },
    {
        "key": "missing_name",
        "title": "缺必填字段副本",
        "waypoints": CODE_DIR / "errors" / "waypoints_missing_name.yaml",
        "result": "不合法，points[0] 缺少 name",
        "fix": "在 points[0] 补回 `name: P1`",
    },
    {
        "key": "out_of_bounds",
        "title": "坐标越界副本",
        "waypoints": CODE_DIR / "errors" / "waypoints_out_of_bounds.yaml",
        "result": "不合法，points[0].x 超出停车区",
        "fix": "把 points[0].x 改回闭区间 [xmin, xmax] 内，例如 2.0",
    },
]
SITE_PATH = CODE_DIR / DEFAULT_MAP_ID / "site.yaml"


def relative_to_week4(path):
    try:
        return str(Path(path).resolve().relative_to(WEEK4_ROOT.resolve()))
    except ValueError:
        return str(path)


def failed_summary(checks):
    failed = [check for check in checks if not check.passed]
    if not failed:
        return "无"
    return "；".join(f"{check.item}: {check.detail}" for check in failed)


def main():
    results = []
    for case in CASES:
        checks, site, waypoints = validate_files(
            SITE_PATH,
            case["waypoints"],
            expected_map_id=DEFAULT_MAP_ID,
        )
        results.append((case, checks, site, waypoints))

    lines = []
    lines.append("# Week4 任务 2 逐项检查记录")
    lines.append("")
    lines.append(f"- 地图标识: `{DEFAULT_MAP_ID}`")
    lines.append(f"- site.yaml: `{relative_to_week4(SITE_PATH)}`")
    lines.append("- 校验程序: `code/validate_site.py`")
    lines.append("- 生成命令: `python3 code/make_validation_record.py`")
    lines.append("- 校验方式: `yaml.safe_load` 读取 YAML；对每个用例独立执行全部检查。")
    lines.append("")
    lines.append("## 结果汇总")
    lines.append("")
    lines.append("| 用例 | waypoints 文件 | 结果 | 未通过项 |")
    lines.append("| --- | --- | --- | --- |")
    for case, checks, _, _ in results:
        passed = sum(1 for check in checks if check.passed)
        status = f"通过 ({passed}/{len(checks)})" if passed == len(checks) else f"未通过 ({passed}/{len(checks)})"
        lines.append(
            f"| {case['title']} | `{relative_to_week4(case['waypoints'])}` | {status} | {failed_summary(checks)} |"
        )
    lines.append("")
    lines.append("## 逐项记录")
    for index, (case, checks, _, _) in enumerate(results, start=1):
        passed = sum(1 for check in checks if check.passed)
        status = "通过" if passed == len(checks) else "未通过"
        lines.append("")
        lines.append(f"### {index}. {case['title']}")
        lines.append("")
        lines.append(f"- 判断: **{status}**（{passed}/{len(checks)}）")
        lines.append(f"- 文件: `site.yaml` + `{relative_to_week4(case['waypoints'])}`")
        lines.append(f"- 结论: {case['result']}")
        lines.append("")
        lines.append("| # | 检查项 | 结果 | 说明 |")
        lines.append("| --- | --- | --- | --- |")
        for check_index, check in enumerate(checks, start=1):
            status_text = "通过" if check.passed else "失败"
            detail = str(check.detail).replace("|", "\\|")
            lines.append(f"| {check_index} | {check.item} | {status_text} | {detail} |")
    lines.append("")
    lines.append("## 错误副本的修正办法")
    lines.append("")
    for case in CASES[1:]:
        lines.append(f"- **{case['title']}**: {case['fix']}。")
    lines.append("")
    lines.append("合法原件未被修改，任务 3 使用 `code/site_a/waypoints.yaml` 和 `code/site_a/site.yaml`。")
    lines.append("")

    record_path = CODE_DIR / "validation_record.md"
    record_path.write_text("\n".join(lines), encoding="utf-8")

    print("=" * 88)
    for case, checks, _, _ in results:
        print(f"[{case['title']}]")
        print(format_check(checks).replace("\n", "\n  "))
        print("-" * 88)
    print("汇总")
    for case, checks, _, _ in results:
        passed = sum(1 for check in checks if check.passed)
        status = "通过" if passed == len(checks) else "未通过"
        print(f"{case['title']}: {status} ({passed}/{len(checks)}) | {failed_summary(checks)}")
    print(f"已生成逐项检查记录: {record_path}")


if __name__ == "__main__":
    main()
