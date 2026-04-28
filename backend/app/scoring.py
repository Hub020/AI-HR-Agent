from typing import Dict, List, Tuple


def score_answer(answer: str, mode: str) -> Tuple[float, List[str]]:
    text = answer.strip()
    length = len(text)
    score = 60.0
    feedback = []

    if length > 80:
        score += 10
        feedback.append("回答长度合适，信息密度较好。")
    else:
        feedback.append("回答偏短，可补充背景-行动-结果结构。")

    if any(k in text for k in ["数据", "指标", "提升", "转化", "性能"]):
        score += 12
        feedback.append("有量化意识，表达更有说服力。")
    else:
        feedback.append("建议加入量化指标，增强可信度。")

    if any(k in text for k in ["风险", "复盘", "方案", "优先级"]):
        score += 8
        feedback.append("具备策略和风险意识。")

    if mode == "stress":
        score -= 4
        feedback.append("压力模式下建议先给结论，再补充细节。")
    elif mode == "challenge":
        score -= 2

    score = max(40.0, min(98.0, score))
    return score, feedback


def aggregate_report(role: str, scores: List[float]) -> Dict[str, object]:
    base = sum(scores) / len(scores) if scores else 0.0
    radar = {
        "表达结构": round(min(100.0, base + 2), 1),
        "逻辑分析": round(min(100.0, base + 1), 1),
        "专业深度": round(min(100.0, base + 3), 1),
        "抗压反应": round(max(30.0, base - 1), 1),
        "岗位匹配": round(min(100.0, base + (2 if role == "frontend" else 1)), 1),
    }
    return {"total_score": round(base, 1), "radar": radar}
