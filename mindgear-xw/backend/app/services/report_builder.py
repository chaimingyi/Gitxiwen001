from __future__ import annotations

from app.models import ParentReport, ParentReportRequest


async def build_parent_report(payload: ParentReportRequest) -> ParentReport:
    correct_count = sum(1 for answer in payload.answers if answer.correct)
    total_count = len(payload.answers)
    vocabulary = [item.word for item in payload.analysis.vocabulary[:8]]

    return ParentReport(
        session_summary_cn=f"本次学习围绕《{payload.analysis.source_title}》进行。孩子完成了材料理解、证据选择和结构化思考训练。",
        materials_cn=f"材料难度估计：{payload.analysis.estimated_level}。",
        skills_practiced_cn=["中心思想识别", "证据定位", "关键词理解", "结构化回答"],
        strengths_cn=[f"互动题完成情况：{correct_count}/{total_count}。"] if total_count else ["已完成材料分析。"],
        struggles_cn=payload.analysis.misconception_risks[:4],
        vocabulary_cn=vocabulary,
        emotion_signal_cn="目前未发现明显挫败信号；正式版本需要结合停顿、重试和输入行为判断。",
        next_recommendation_cn="下次建议继续训练 evidence-based answer，并控制开放题数量在 2-3 道以内。",
    )
