#!/usr/bin/env python3
"""Print 20% progress reports, optionally driven by the v2 selection matrix."""
import argparse
import json
from pathlib import Path
import sys

try:
    from .selection_plan import build_plan
except ImportError:
    from selection_plan import build_plan

MODELS = {
    "full": {
        20: ("项目/素材分析、权限、数据与分镜设计", 240),
        40: ("5–10秒横版预览 MP4 + 横版 GIF 已提交确认", 400),
        60: ("中文多选输出制作", 1000),
        80: ("中文多选输出渲染与视觉验收", 1600),
        100: ("最终校验与 ZIP 交付", 1600),
    },
    "english": {
        20: ("文本提取与英文对照表", 160),
        40: ("对照表确认与替换准备", 240),
        60: ("英文文字层替换与关键帧检查", 400),
        80: ("英文所选输出渲染", 640),
        100: ("英文所选输出核验与交付", 800),
    },
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=sorted(MODELS), required=True)
    parser.add_argument("--percent", type=int, required=True)
    parser.add_argument("--actual", type=float, help="Real cumulative points supplied by the platform")
    parser.add_argument("--brief", help="v2 project-brief JSON; makes estimates follow selected outputs")
    args = parser.parse_args()
    model = MODELS[args.mode]
    if args.percent not in model:
        parser.error("--percent must be one of " + ", ".join(map(str, sorted(model))))
    stage, _ = model[args.percent]
    selected_files = []
    if args.brief:
        brief = json.loads(Path(args.brief).read_text(encoding="utf-8"))
        plan = build_plan(brief, "zh" if args.mode == "full" else "en")
        selected_files = plan["files"]
        total = plan["estimatedPoints"]
        if args.mode == "full":
            fractions = {20: None, 40: None, 60: 0.5, 80: 1.0, 100: 1.0}
            fraction = fractions[args.percent]
            cumulative = model[args.percent][1] if fraction is None else 400 + round(total * fraction)
        else:
            cumulative = round(total * {20: 0.2, 40: 0.3, 60: 0.5, 80: 0.8, 100: 1.0}[args.percent])
        stage += "（按实际选择估算）"
    else:
        cumulative = model[args.percent][1]
    if args.brief and args.percent > 20:
        previous_percent = args.percent - 20
        if args.mode == "full":
            previous_fraction = {20: None, 40: None, 60: 0.5, 80: 1.0, 100: 1.0}[previous_percent]
            previous = model[previous_percent][1] if previous_fraction is None else 400 + round(total * previous_fraction)
        else:
            previous = round(total * {20: 0.2, 40: 0.3, 60: 0.5, 80: 0.8, 100: 1.0}[previous_percent])
    elif not args.brief and args.percent > 20:
        previous = model[args.percent - 20][1]
    else:
        previous = 0
    if args.actual is not None:
        points = f"当前实测消耗：{args.actual:g} 积分"
    else:
        points = f"估算消耗：{cumulative} 积分"
    suffix = f" 本次输出：{', '.join(selected_files)}。" if selected_files else ""
    if args.brief and not selected_files and args.percent >= 60:
        suffix = " 本次未选择后续输出，不安排渲染。"
    print(f"目前进行到：{stage}；已完成 {args.percent}%；{points}（本阶段估算新增 {cumulative - previous} 积分）。实际以客户端计数为准。{suffix}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
