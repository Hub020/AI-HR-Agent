from dataclasses import dataclass, field
from typing import Dict, List, Tuple
from uuid import uuid4

from .question_bank import FOLLOW_UP_RULES, QUESTION_BANK
from .scoring import aggregate_report, score_answer


@dataclass
class InterviewSession:
    session_id: str
    candidate_name: str
    role: str
    language: str
    mode: str
    round_index: int = 0
    stage: str = "opening"
    done: bool = False
    questions: List[str] = field(default_factory=list)
    answers: List[str] = field(default_factory=list)
    scores: List[float] = field(default_factory=list)


class InterviewEngine:
    def __init__(self) -> None:
        self.sessions: Dict[str, InterviewSession] = {}

    def create_session(self, candidate_name: str, role: str, language: str, mode: str) -> InterviewSession:
        sid = str(uuid4())
        base_questions = QUESTION_BANK.get(role, QUESTION_BANK["frontend"])
        session = InterviewSession(
            session_id=sid,
            candidate_name=candidate_name,
            role=role,
            language=language,
            mode=mode,
            questions=base_questions.copy(),
        )
        self.sessions[sid] = session
        return session

    def get_session(self, session_id: str) -> InterviewSession:
        if session_id not in self.sessions:
            raise KeyError("session not found")
        return self.sessions[session_id]

    def current_question(self, session: InterviewSession) -> str:
        if session.done:
            return "面试已结束。"
        return session.questions[min(session.round_index, len(session.questions) - 1)]

    def answer_and_next(self, session: InterviewSession, answer: str) -> Tuple[str, bool, List[str]]:
        session.answers.append(answer)
        score, feedback = score_answer(answer, session.mode)
        session.scores.append(score)

        if session.round_index < len(session.questions) - 1:
            follow_up = FOLLOW_UP_RULES[session.round_index % len(FOLLOW_UP_RULES)]
            next_question = f"{session.questions[session.round_index + 1]}（追问：{follow_up}）"
            session.round_index += 1
            session.stage = "deep_dive" if session.round_index < len(session.questions) - 1 else "closing"
            return next_question, False, feedback

        session.done = True
        session.stage = "completed"
        return "本轮面试结束，请查看面试报告。", True, feedback

    def build_report(self, session: InterviewSession) -> dict:
        summary = aggregate_report(session.role, session.scores)
        highlights = [
            "回答有结构，能围绕问题核心展开。",
            "在关键问题中体现了结果导向和执行意识。",
        ]
        risks = [
            "部分回答缺少具体数字支撑。",
            "高压追问下结论表达可以更前置。",
        ]
        seven_day_plan = [
            "Day1: 复盘本次回答，补齐每题量化指标。",
            "Day2: 练习 STAR 模板，控制在 90 秒内。",
            "Day3: 做 1 轮压力面试，重点训练先结论后论据。",
            "Day4: 复训行业高频题并记录错题。",
            "Day5: 针对薄弱维度做专项练习 30 分钟。",
            "Day6: 完整模拟一轮并自评。",
            "Day7: 对比第一次报告，输出提升总结。",
        ]
        return {
            "session_id": session.session_id,
            "candidate_name": session.candidate_name,
            "role": session.role,
            "total_score": summary["total_score"],
            "radar": summary["radar"],
            "highlights": highlights,
            "risks": risks,
            "seven_day_plan": seven_day_plan,
        }
