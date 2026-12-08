#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""coverage.py —— 考点覆盖核查（3.0 骨架版）。

按约定：只做「简单汇报」，在终端打一句汇总，不生成任何报告文件。
默认完全只读，不改动磁盘；仅当显式给 --write 时才把 status 回写账本。

用法：
  python scripts/coverage.py --topics topics/
  python scripts/coverage.py --topics topics/ --ledger keypoints.json
  python scripts/coverage.py --topics topics/ --ledger keypoints.json --write
"""
import argparse
import json
import os
import re
import sys

# 与 wrongbook.py 的 norm() 保持一致的归一化：便于中文/LaTeX 记号的别名匹配
_SUB = str.maketrans("₀₁₂₃₄₅₆₇₈₉⁰¹²³⁴⁵⁶⁷⁸⁹", "01234567890123456789")


def norm(s):
    s = str(s or "")
    s = (s.replace("$", "").replace("\\", "").replace("{", "")
          .replace("}", "").replace("_", "").replace("^", ""))
    return s.translate(_SUB).lower()


def load_topics(topics_dir):
    """返回 [(topic_id, 归一化后的正文大串)]"""
    out = []
    if not os.path.isdir(topics_dir):
        print("[错误] 知识点目录不存在：%s" % topics_dir, file=sys.stderr)
        sys.exit(2)
    for name in sorted(f for f in os.listdir(topics_dir) if f.lower().endswith(".json")):
        with open(os.path.join(topics_dir, name), "r", encoding="utf-8") as f:
            d = json.load(f)
        tid = d.get("id") or os.path.splitext(name)[0]
        parts = [d.get("title", ""), d.get("oneLiner", "")]
        for sec in d.get("sections", []):
            for k in ("md", "latex", "note", "title", "code"):
                if isinstance(sec.get(k), str):
                    parts.append(sec[k])
            for it in (sec.get("items") or []):
                if isinstance(it, str):
                    parts.append(it)
            for r in (sec.get("rows") or []):
                if isinstance(r, dict):
                    parts += [str(r.get("sym", "")), str(r.get("meaning", ""))]
        for q in d.get("quiz", []):
            parts.append(str(q.get("q", "")))
        for c in d.get("flashcards", []):
            parts += [str(c.get("front", "")), str(c.get("back", ""))]
        out.append((tid, norm(" ".join(parts))))
    return out


def cover_map(topics, keypoints):
    """每个考点由哪些 topic 覆盖：显式 coveredBy + 别名/术语在正文里的命中。"""
    result = {}
    for kp in keypoints:
        terms = [kp.get("term", "")] + list(kp.get("aliases") or [])
        hit = []
        for tid, hay in topics:
            if any(norm(t) and norm(t) in hay for t in terms):
                hit.append(tid)
        declared = [t for t in (kp.get("coveredBy") or []) if t]
        result[kp.get("id") or kp.get("term")] = sorted(set(hit) | set(declared))
    return result


def main():
    ap = argparse.ArgumentParser(description="考点覆盖核查（简短汇报，不产出报告文件）")
    ap.add_argument("--topics", required=True, help="知识点 JSON 目录")
    ap.add_argument("--ledger", default=None, help="考点账本 keypoints.json（可选）")
    ap.add_argument("--write", action="store_true",
                     help="把覆盖结果回写账本的 coveredBy/status（默认只读，不写盘）")
    args = ap.parse_args()

    topics = load_topics(args.topics)

    # 无账本时：退化为结构汇报，只数页面与要素，不判定覆盖
    if not args.ledger:
        print("共 %d 个知识点页面；未提供考点账本，跳过覆盖判定。"
              "指定 --ledger keypoints.json 可看覆盖汇总。" % len(topics))
        return

    if not os.path.isfile(args.ledger):
        print("[错误] 账本不存在：%s" % args.ledger, file=sys.stderr)
        sys.exit(2)
    with open(args.ledger, "r", encoding="utf-8") as f:
        ledger = json.load(f)
    kps = ledger.get("keypoints", [])
    cov = cover_map(topics, kps)

    covered, partial, uncovered = [], [], []
    for kp in kps:
        cid = kp.get("id") or kp.get("term")
        n = len(cov.get(cid, []))
        if n >= 2:
            covered.append(kp.get("term"))
        elif n == 1:
            partial.append(kp.get("term"))
        else:
            uncovered.append(kp.get("term"))

    # 简单汇报：一行汇总 + 一行缺口，不落盘
    print("覆盖核查：共 %d 个考点，充分 %d、单页 %d、未覆盖 %d。"
          % (len(kps), len(covered), len(partial), len(uncovered)))
    if uncovered:
        print("未覆盖：%s" % "、".join(uncovered))
    elif partial:
        print("仅单页覆盖（可补强）：%s" % "、".join(partial))
    else:
        print("全部考点已覆盖。")

    if args.write:
        for kp in kps:
            cid = kp.get("id") or kp.get("term")
            n = len(cov.get(cid, []))
            kp["coveredBy"] = cov.get(cid, [])
            kp["status"] = "covered" if n >= 2 else ("partial" if n == 1 else "uncovered")
        with open(args.ledger, "w", encoding="utf-8") as f:
            json.dump(ledger, f, ensure_ascii=False, indent=2)
        print("已回写账本：%s" % args.ledger)


if __name__ == "__main__":
    main()
