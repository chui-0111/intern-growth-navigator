def calculate_risk_score(completion_rate, sentiment, repeated_questions, feedback_delay_days):
    """计算 0-100 的成长支持风险分，分数越高越需要及时支持。"""
    completion_risk = max(0, 1 - completion_rate) * 45
    sentiment_risk = {"positive": 0, "neutral": 12, "negative": 25}.get(sentiment, 12)
    question_risk = min(repeated_questions, 5) / 5 * 15
    delay_risk = min(feedback_delay_days, 7) / 7 * 15
    return round(min(100, completion_risk + sentiment_risk + question_risk + delay_risk))


def risk_level(score):
    if score >= 55:
        return "High"
    if score >= 30:
        return "Medium"
    return "Low"


def risk_reason(record):
    reasons = []
    completion_rate = record["completed"] / record["assigned"]
    if completion_rate < 0.65:
        reasons.append(f"任务完成率仅 {completion_rate:.0%}")
    elif completion_rate < 0.85:
        reasons.append(f"任务完成率 {completion_rate:.0%}，仍有提升空间")
    else:
        reasons.append(f"任务完成率达到 {completion_rate:.0%}")

    sentiment_text = {"positive": "积极", "neutral": "一般", "negative": "低落"}[record["sentiment"]]
    reasons.append(f"最近签到状态为“{sentiment_text}”")
    if record["repeated_questions"] >= 3:
        reasons.append(f"同类问题重复出现 {record['repeated_questions']} 次")
    if record["mentor_feedback_delay_days"] >= 3:
        reasons.append(f"导师反馈已等待 {record['mentor_feedback_delay_days']} 天")
    return "；".join(reasons) + "。"


def recommended_action(record):
    completion_rate = record["completed"] / record["assigned"]
    if record["sentiment"] == "negative":
        return "今天安排一次 15 分钟支持性沟通，共同确定一个两天内可完成的小目标。"
    if record["mentor_feedback_delay_days"] >= 4:
        return "今天补充明确反馈，并写清修改优先级、完成标准和下次检查时间。"
    if record["repeated_questions"] >= 3:
        return "提供一份对应资料，请实习生先总结理解，再用一个实际任务验证。"
    if completion_rate < 0.65:
        return "重新拆分当前任务，只保留本周最高优先级，并确认交付样例。"
    return "肯定当前进展，并安排一个范围可控、可独立负责的进阶任务。"
