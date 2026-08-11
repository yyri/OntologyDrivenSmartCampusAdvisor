# -*- coding: utf-8 -*-
"""测试 SmartCampus Web API"""
import sys
import urllib.request
import json

sys.stdout.reconfigure(encoding="utf-8")

BASE = "http://localhost:8772"


def get(path):
    resp = urllib.request.urlopen(f"{BASE}{path}")
    return json.loads(resp.read().decode("utf-8"))


def ask(question, scenario="campus"):
    body = json.dumps({"question": question}).encode("utf-8")
    url = f"{BASE}/api/{scenario}/ask"
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    resp = urllib.request.urlopen(req)
    return json.loads(resp.read().decode("utf-8"))


def main():
    # 1. Stats
    print("=" * 60)
    print("  1. Campus Stats")
    print("=" * 60)
    stats = get("/api/campus/stats")
    kg = stats["kg"]
    print(f"  实体: {kg['entities']}  关系: {kg['relations']}  推理事实: {kg['inferred_facts']}")
    print(f"  规则: {stats['rules']} 条")

    # 2. 问答测试
    questions = [
        "Alice 下学期该修什么课？",
        "Eve 适合什么职业方向？",
        "Carol 想成为数据科学家，还差什么？",
        "Bob 能选 ML401 吗？",
    ]

    for q in questions:
        print()
        print("=" * 60)
        print(f"  Q: {q}")
        print("=" * 60)
        data = ask(q)
        print(f"  意图: {data['intent']}")
        print(f"  学生: {data.get('student', '?')}")
        print()
        print("  ---- 答案 ----")
        print(data["answer"])
        print()
        print("  ---- 推理管线 ----")
        for step in data.get("pipeline", []):
            print(f"  Step {step['step']}: [{step['phase']}] {step['action']}")
            if step.get("result"):
                print(f"         -> {step['result']}")
        print()
        print("  ---- 推理链 ----")
        for r in data.get("reasoning", []):
            print(f"  [{r['rule']}] {r['rule_desc']}")
            print(f"    目标: {r['goal']}")
            print(f"    结论: {r['conclusion']}")
            print(f"    hops: {len(r['hops'])} 步")
            for h in r["hops"][:5]:
                print(f"      {h['from_label']} --{h['predicate']}--> {h['to_label']}")
                print(f"        reason: {h['reason']}")
            if len(r["hops"]) > 5:
                print(f"      ... (共 {len(r['hops'])} 步)")
            print(f"    focus: {[f['note'] for f in r.get('focus', [])]}")
        print()
        print(f"  涉及实体: {len(data.get('involved', []))} 个")
        print(f"  子图: {len(data.get('subgraph', {}).get('nodes', []))} 节点 / {len(data.get('subgraph', {}).get('edges', []))} 边")


if __name__ == "__main__":
    main()
