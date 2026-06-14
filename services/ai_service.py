import json
import os


def _api_key():
    key = os.getenv("OPENAI_API_KEY")
    try:
        import streamlit as st
        key = key or st.secrets.get("OPENAI_API_KEY")
    except Exception:
        pass
    return key


def _confusion_action(confusion):
    if any(word in confusion for word in ["没有任务", "不知道", "做什么", "方向"]):
        return "先列出三项可主动完成的小任务，带着优先级建议与导师确认"
    if any(word in confusion for word in ["不敢问", "沟通", "导师", "提问"]):
        return "使用“背景、已尝试、卡点、希望确认”四段式整理一次提问"
    if any(word in confusion for word in ["不会", "不熟悉", "学习"]):
        return "找到一个优秀样例，拆解方法后完成一次小范围模仿练习"
    if any(word in confusion for word in ["优先级", "太多", "安排"]):
        return "按业务影响和截止时间排序，只保留本周最重要的一个交付"
    return f"围绕“{confusion}”整理现状、已尝试方法和希望获得的支持"


def generate_growth_plan(department, role, stage, confusion, knowledge_base):
    playbook = knowledge_base["role_playbooks"][role]
    stage_focus = knowledge_base["task_expectations"][stage]
    stage_label = {"30-day": "第 1-30 天｜适应期", "60-day": "第 31-60 天｜独立期", "90-day": "第 61-90 天｜贡献期"}[stage]
    scenario_action = _confusion_action(confusion)
    tasks = list(playbook["tasks"])
    tasks.insert(0, scenario_action)
    return {
        "当前阶段判断": f"{stage_label}。{stage_focus} 当前困惑是“{confusion}”，本周应先缩小问题范围，再形成一次可验证的小交付。",
        "本周学习重点": f"{department} · {role}：{playbook['focus']}。",
        "本周任务清单": [f"{index}. {task}" for index, task in enumerate(tasks, 1)],
        "推荐沟通对象": playbook["contact"],
        "可以直接复制给导师的沟通话术": f"导师您好，我目前处于{stage_label}，正在重点学习“{playbook['focus']}”。我现在的困惑是“{confusion}”。我计划先完成“{scenario_action}”，并在本周五前提交结果。想请您帮我确认这个优先级是否合适，以及完成标准是否需要补充。",
        "完成标准": playbook["standard"] + "；同时能用三句话说明本周学到了什么、解决了什么、下一步是什么。",
    }


def _match_faq(question, knowledge_base):
    best_item = None
    best_score = 0
    for item in knowledge_base["internship_faq"]:
        score = sum(keyword in question for keyword in item.get("keywords", []))
        if score > best_score:
            best_item, best_score = item, score
    return best_item if best_score else None


def _mock_answer(question, knowledge_base):
    match = _match_faq(question, knowledge_base)
    guidance = match["answer"] if match else "先明确希望达成的结果，再记录已尝试的方法和具体卡点，最后带着一个可选择的下一步向导师确认。"
    return {
        "直接建议": guidance,
        "现在就做": [
            "用一句话写下你希望本周完成的结果。",
            "列出你已经尝试过的方法和仍不确定的地方。",
            "选择一个 30 分钟内可以开始的小行动，并告诉导师你何时反馈结果。",
        ],
        "可复制给导师的话术": f"导师您好，我想请教：{question} 我目前已经了解/尝试了【请补充】，现在主要卡在【请补充】。我准备先做【下一步】，想请您帮我确认方向是否合适。",
        "完成后的自检": "我是否明确了下一步、完成时间和需要导师确认的具体问题？",
    }


def answer_question(question, knowledge_base):
    key = _api_key()
    if not key:
        return _mock_answer(question, knowledge_base), "本地模拟 AI"
    try:
        from openai import OpenAI

        client = OpenAI(api_key=key)
        response = client.responses.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            input=[
                {"role": "system", "content": "你是业务部实习生成长教练。请使用中文，给出具体、简洁、可执行的结构化建议，并提供可复制给导师的话术。"},
                {"role": "user", "content": f"知识库：{json.dumps(knowledge_base, ensure_ascii=False)}\n问题：{question}"},
            ],
        )
        return response.output_text, "OpenAI 在线模式"
    except Exception:
        return _mock_answer(question, knowledge_base), "本地模拟 AI（在线调用失败后回退）"
