#!/usr/bin/env python3
"""Inspect SOP artifacts and acceptance records for a project."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mcp_server.sop import (
    PHASES,
    format_next,
    format_status,
    initialize_learnings,
    inspect_phases,
    prerequisites_missing,
    project_root,
)


def main():
    parser = argparse.ArgumentParser(description="SOP 阶段检查脚本")
    parser.add_argument("--target-dir", help="项目目录，默认使用插件所在目录")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--phase", choices=PHASES, help="检查指定阶段的前置条件")
    action.add_argument("--list", action="store_true", help="列出各阶段的产物或验收状态")
    action.add_argument("--next", action="store_true", help="显示下一个缺少产物或验收结论的必需阶段")
    action.add_argument("--init-learnings", action="store_true", help="创建缺失的经验库文件")
    args = parser.parse_args()
    if not any((args.phase, args.list, args.next, args.init_learnings)):
        parser.print_help()
        return 0

    try:
        root = project_root(args.target_dir)
        if args.init_learnings:
            print(f"经验库目录：{initialize_learnings(root)}")
            return 0
        statuses = inspect_phases(root)
    except (OSError, ValueError) as error:
        print(f"❌ {error}", file=sys.stderr)
        return 1

    if args.list:
        print(format_status(root, statuses))
    elif args.next:
        print(format_next(statuses))
    else:
        issues = prerequisites_missing(statuses, args.phase)
        if issues:
            print("❌ 前置条件未满足:\n- " + "\n- ".join(issues))
            return 1
        print("✅ 前置条件已满足")
    return 0


if __name__ == "__main__":
    sys.exit(main())
