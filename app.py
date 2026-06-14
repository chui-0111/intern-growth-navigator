from collections import Counter

import pandas as pd
import streamlit as st

from services.ai_service import answer_question, generate_growth_plan
from services.data_loader import build_intern_records, load_json
from services.risk_score import calculate_risk_score, recommended_action, risk_level, risk_reason

st.set_page_config(page_title="实习能量站", page_icon="⚡", layout="wide")

st.markdown(
    """
    <style>
    .block-container {padding-top: 2rem; padding-bottom: 3rem;}
    .hero {padding: 1.7rem; border-radius: 18px; background: linear-gradient(120deg,#17345f,#247d91); color: white; margin-bottom: 1rem;}
    .hero h1 {margin: 0; font-size: 2.25rem;}
    .hero p {margin: .45rem 0 0; opacity: .9;}
    .card {padding: 1rem; border: 1px solid #dce3ea; border-radius: 14px; background: white; margin-bottom: .8rem; line-height:1.8;}
    .stage {padding: .9rem 1rem; border-left: 5px solid #ffb000; border-radius: 8px; background: #fff7df; font-weight: 700; margin: .6rem 0 1rem;}
    .low {color:#16835b;font-weight:700}.medium {color:#c17b00;font-weight:700}.high {color:#c43d4b;font-weight:700}
    .small-note {padding:.75rem 1rem;background:#f2f7fa;border-radius:10px;color:#345;}
    </style>
    """,
    unsafe_allow_html=True,
)

STAGE_LABELS = {
    "30-day": "第 1-30 天｜适应期",
    "60-day": "第 31-60 天｜独立期",
    "90-day": "第 61-90 天｜贡献期",
}
RISK_LABELS = {"Low": "低风险", "Medium": "中风险", "High": "高风险"}
SENTIMENT_LABELS = {"positive": "积极", "neutral": "一般", "negative": "低落"}


@st.cache_data
def get_data():
    records = build_intern_records()
    for record in records:
        record["completion_rate"] = record["completed"] / record["assigned"]
        record["risk_score"] = calculate_risk_score(
            record["completion_rate"],
            record["sentiment"],
            record["repeated_questions"],
            record["mentor_feedback_delay_days"],
        )
        record["risk_level"] = risk_level(record["risk_score"])
    return records, load_json("knowledge_base.json")


records, knowledge_base = get_data()
df = pd.DataFrame(records)


def hero(title, description):
    st.markdown(
        f'<div class="hero"><h1>{title}</h1><p>Intern Growth Navigator</p><p>{description}</p></div>',
        unsafe_allow_html=True,
    )


def render_structured(content):
    if isinstance(content, str):
        st.markdown(content)
        return
    for heading, value in content.items():
        st.subheader(heading)
        if isinstance(value, list):
            for item in value:
                st.markdown(f"- {item}")
        else:
            st.write(value)


def render_growth_plan(plan):
    st.markdown(f'<div class="stage">当前阶段：{plan["当前阶段判断"]}</div>', unsafe_allow_html=True)
    for heading in ["本周学习重点", "本周任务清单", "推荐沟通对象", "可以直接复制给导师的沟通话术", "完成标准"]:
        st.subheader(heading)
        value = plan[heading]
        if isinstance(value, list):
            for item in value:
                st.markdown(f"- {item}")
        elif heading == "可以直接复制给导师的沟通话术":
            st.code(value, language=None)
        else:
            st.write(value)


def home_page():
    hero("实习能量站", "业务部新人成长导航智能看板")
    completion = df["completed"].sum() / df["assigned"].sum()
    cols = st.columns(4)
    cols[0].metric("在岗实习生", f"{len(df)} 人")
    cols[1].metric("整体任务完成率", f"{completion:.0%}")
    cols[2].metric("高风险需跟进", f"{(df['risk_level'] == 'High').sum()} 人")
    cols[3].metric("覆盖业务部门", f"{df['department'].nunique()} 个")
    st.subheader("让新人知道下一步，让导师知道如何带，让 HR 知道哪里需要支持")
    left, right = st.columns([1.25, 1])
    with left:
        st.markdown(
            """
            - **实习生**：生成贴合岗位与当前困惑的成长路径，获得可执行建议。
            - **导师**：快速识别带教风险，看到风险原因和具体跟进行动。
            - **HR**：从部门进度、常见问题和风险分布判断本周支持重点。
            """
        )
        st.info("请从左侧导航进入不同角色的演示场景。")
    with right:
        st.subheader("部门平均任务进度")
        snapshot = df.groupby("department")["completion_rate"].mean().mul(100).round(1)
        st.bar_chart(snapshot, color="#247d91")


def growth_map_page():
    hero("我的成长路径", "根据部门、岗位、阶段与真实困惑，生成本周可执行计划")
    col1, col2 = st.columns(2)
    department = col1.selectbox("选择部门", sorted(df["department"].unique()))
    department_roles = sorted(df.loc[df["department"] == department, "role"].unique())
    role = col2.selectbox("选择岗位", department_roles, key=f"role_{department}")
    stage = col1.selectbox(
        "当前入职阶段",
        list(STAGE_LABELS),
        format_func=lambda value: STAGE_LABELS[value],
    )
    confusion = col2.text_input("当前最困惑的问题", placeholder="例如：我没有具体任务，不知道应该主动做什么")
    st.caption(f"已匹配：{department} · {role} · {STAGE_LABELS[stage]}")
    if st.button("生成我的本周成长方案", type="primary"):
        confusion = confusion.strip() or "我不确定本周应该优先完成什么"
        plan = generate_growth_plan(department, role, stage, confusion, knowledge_base)
        st.success("已生成一份与当前场景匹配的成长方案。")
        render_growth_plan(plan)


def qa_page():
    hero("AI 能量问答站", "把模糊焦虑转化为下一步行动和可直接发送的沟通话术")
    st.caption("默认使用稳定的本地模拟 AI，无需 API 密钥；配置 OpenAI API 密钥后可切换在线模式。")
    examples = [
        "我第一周不知道该做什么怎么办？",
        "我不敢频繁问导师怎么办？",
        "我没有具体任务应该主动做什么？",
        "销售实习生第一周应该学习什么？",
        "产品实习生如何准备需求评审？",
        "研发实习生遇到问题怎么向导师提问？",
    ]
    question = st.text_area("请输入你的问题", placeholder=examples[0])
    if st.button("获取结构化建议", type="primary"):
        if not question.strip():
            st.warning("请先输入一个具体问题。")
        else:
            with st.spinner("正在整理可执行建议..."):
                response, mode = answer_question(question.strip(), knowledge_base)
            st.caption(f"回答模式：{mode}")
            render_structured(response)
    st.subheader("课堂演示可直接提问")
    for example in examples:
        st.markdown(f"- {example}")


def mentor_dashboard_page():
    hero("导师带教看板", "从风险信号快速判断谁需要支持、为什么、今天可以做什么")
    mentors = sorted(df["mentor"].unique())
    mentor = st.selectbox("选择导师带教组合", mentors)
    subset = df[df["mentor"] == mentor].sort_values("risk_score", ascending=False)
    c1, c2, c3 = st.columns(3)
    c1.metric("带教实习生", f"{len(subset)} 人")
    c2.metric("需要重点关注", f"{subset['risk_level'].isin(['High', 'Medium']).sum()} 人")
    c3.metric("平均任务完成率", f"{subset['completion_rate'].mean():.0%}")
    st.caption("风险分由任务完成率、签到情绪、重复提问次数和导师反馈等待天数组成，用于支持优先级判断。")
    for _, intern in subset.iterrows():
        css = intern["risk_level"].lower()
        questions = "；".join(intern["recent_questions"])
        st.markdown(
            f"""
            <div class="card">
              <b>{intern['name']}</b> · {intern['role']} · {STAGE_LABELS[intern['stage']]}<br>
              <b>当前状态：</b>{intern['completed']}/{intern['assigned']} 项任务完成 · 签到状态：{SENTIMENT_LABELS[intern['sentiment']]}<br>
              <b>风险等级：</b><span class="{css}">{RISK_LABELS[intern['risk_level']]}（{intern['risk_score']}/100）</span><br>
              <b>判断原因：</b>{risk_reason(intern)}<br>
              <b>近期问题：</b>{questions}<br>
              <b>建议导师下一步：</b>{recommended_action(intern)}
            </div>
            """,
            unsafe_allow_html=True,
        )


def hr_dashboard_page():
    hero("HR 成长驾驶舱", "用项目级数据发现共性问题，并安排本周支持动作")
    overall = df["completed"].sum() / df["assigned"].sum()
    c1, c2, c3 = st.columns(3)
    c1.metric("整体任务完成率", f"{overall:.1%}")
    c2.metric("平均风险分", f"{df['risk_score'].mean():.0f}/100")
    c3.metric("积极签到占比", f"{(df['sentiment'] == 'positive').mean():.0%}")
    st.progress(overall, text=f"整体任务完成率：{overall:.1%}")
    st.markdown('<div class="small-note">HR 建议：关注未完成任务是否集中在入职早期，并推动导师明确任务范围与完成标准。</div>', unsafe_allow_html=True)

    left, right = st.columns(2)
    with left:
        st.subheader("各部门平均进度")
        dept_progress = df.groupby("department")["completion_rate"].mean().mul(100).round(1)
        st.bar_chart(dept_progress, color="#247d91")
        lowest_dept = dept_progress.idxmin()
        st.caption(f"行动解读：{lowest_dept}当前平均进度最低，建议本周访谈该部门导师，确认是否存在任务分配或资源障碍。")

        st.subheader("风险分布")
        risk_counts = df["risk_level"].map(RISK_LABELS).value_counts().reindex(["低风险", "中风险", "高风险"], fill_value=0)
        st.bar_chart(risk_counts, color="#c17b00")
        st.caption("行动解读：高风险实习生应在 48 小时内完成一次支持性沟通；中风险实习生纳入本周导师例会复盘。")
    with right:
        st.subheader("实习生高频问题")
        all_questions = [question for questions in df["recent_questions"] for question in questions]
        question_counts = pd.Series(Counter(all_questions)).sort_values(ascending=False).head(7)
        st.bar_chart(question_counts, horizontal=True, color="#5d5fef")
        st.caption("行动解读：将重复出现的问题整理成新人 FAQ 或微课，减少实习生等待和导师重复回答。")

        st.subheader("优先支持名单")
        priority = df.nlargest(5, "risk_score")[["name", "department", "mentor", "risk_level", "risk_score"]].copy()
        priority["risk_level"] = priority["risk_level"].map(RISK_LABELS)
        priority.columns = ["姓名", "部门", "导师", "风险等级", "风险分"]
        st.dataframe(priority, hide_index=True, use_container_width=True)
        st.caption("行动解读：HR 先确认导师是否已知情，再跟进支持动作、负责人和完成时间。")

    st.subheader("本周 HR 重点跟进事项")
    high_risk = df[df["risk_level"] == "High"]
    delayed = df[df["mentor_feedback_delay_days"] >= 4]
    repeated = df[df["repeated_questions"] >= 3]
    st.markdown(
        f"""
        1. **高风险个案跟进：** 与 {len(high_risk)} 位高风险实习生及其导师确认支持计划。
        2. **缩短反馈等待：** 推动 {len(delayed)} 位反馈等待超过 3 天的实习生在 48 小时内收到明确反馈。
        3. **建设共性知识库：** 针对 {len(repeated)} 位存在重复提问的实习生，补充新人 FAQ 或岗位学习材料。
        4. **复盘低进度部门：** 与 {lowest_dept}导师代表确认任务分配、带教时间和资源障碍。
        """
    )


pages = {
    "首页": home_page,
    "我的成长路径": growth_map_page,
    "AI 能量问答站": qa_page,
    "导师带教看板": mentor_dashboard_page,
    "HR 成长驾驶舱": hr_dashboard_page,
}

with st.sidebar:
    st.title("⚡ 实习能量站")
    st.caption("Intern Growth Navigator")
    page = st.radio("页面导航", list(pages))
    st.divider()
    st.caption("课程作业演示 · 本地 JSON 数据 · 无需 API 密钥")

pages[page]()
