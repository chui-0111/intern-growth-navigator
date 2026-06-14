# 实习能量站

> Intern Growth Navigator  
> 「实习能量站」业务部新人成长导航智能看板

## 项目简介

实习能量站是一个面向业务部实习生、导师和 HR 的 Streamlit 课程作业演示。项目使用本地 JSON 模拟 20 位来自研发部、产品部和销售部的实习生，通过成长路径、AI 问答、导师带教看板和 HR 成长驾驶舱，把新人困惑转化为具体行动。

核心功能：

- 五个中文页面：首页、我的成长路径、AI 能量问答站、导师带教看板、HR 成长驾驶舱
- 部门与岗位严格联动，避免生成不匹配的成长方案
- 根据部门、岗位、入职阶段和当前困惑生成场景化本周计划
- 默认使用确定性的本地模拟 AI，无需 OpenAI API 密钥
- 可选 OpenAI 在线回答模式，调用失败时自动回退到本地模拟 AI
- 根据任务完成率、签到情绪、重复提问和导师反馈延迟计算支持风险
- 使用本地 JSON 文件，不依赖数据库

## 本地运行方式

```powershell
cd intern-growth-navigator
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

启动后访问：`http://localhost:8501`

### 可选 OpenAI 在线模式

不配置密钥时，项目默认使用稳定的本地模拟 AI。需要体验在线回答时，可设置：

```powershell
$env:OPENAI_API_KEY="你的密钥"
$env:OPENAI_MODEL="gpt-4.1-mini"
streamlit run app.py
```

也可以在 Streamlit secrets 中配置：

```toml
# .streamlit/secrets.toml
OPENAI_API_KEY = "你的密钥"
```

## Streamlit 部署方式

1. 将 `intern-growth-navigator` 项目推送到 GitHub 仓库。
2. 登录 [Streamlit Community Cloud](https://share.streamlit.io)。
3. 新建应用，选择仓库、分支和入口文件 `app.py`。
4. 直接部署即可使用本地模拟 AI，不需要配置任何密钥。
5. 如需在线 AI，在应用的 **Settings > Secrets** 中添加 `OPENAI_API_KEY`。

## 项目结构

```text
intern-growth-navigator/
├── app.py
├── requirements.txt
├── README.md
├── data/
│   ├── interns.json
│   ├── knowledge_base.json
│   ├── tasks.json
│   └── checkins.json
├── services/
│   ├── __init__.py
│   ├── ai_service.py
│   ├── risk_score.py
│   └── data_loader.py
└── assets/
    └── .gitkeep
```

## 3 分钟演示流程

1. **0:00-0:30 首页**  
   介绍产品服务的三类角色，并展示整体完成率、高风险人数和部门进度。

2. **0:30-1:20 我的成长路径**  
   选择“产品部”和“产品经理实习生”，展示岗位会随部门联动；选择“第 1-30 天”，输入“我没有具体任务，不知道应该主动做什么”，生成本周成长方案并展示可复制给导师的话术。

3. **1:20-1:50 AI 能量问答站**  
   提问“我不敢频繁问导师怎么办？”，说明项目无 API 密钥也能稳定回答，并展示结构化行动建议。

4. **1:50-2:20 导师带教看板**  
   选择一位导师，展示实习生风险等级、判断原因、近期问题和导师今天可执行的动作。

5. **2:20-3:00 HR 成长驾驶舱**  
   展示部门进度、高频问题和风险分布，讲解每张图下方的行动建议，以及“本周 HR 重点跟进事项”。

## 风险评分逻辑说明

风险分范围为 0-100，分数越高，代表越需要及时提供成长支持：

| 信号 | 最高分值 | 说明 |
|---|---:|---|
| 未完成任务比例 | 45 | 完成率越低，风险分越高 |
| 签到情绪 | 25 | 积极为 0 分，一般为 12 分，低落为 25 分 |
| 重复提问次数 | 15 | 同类问题反复出现可能说明知识支持不足 |
| 导师反馈延迟 | 15 | 等待反馈时间越长，风险分越高 |

- 低风险：小于 30 分
- 中风险：30-54 分
- 高风险：55 分及以上

风险分只用于判断支持优先级，不用于正式员工绩效评价。

## 作业提交说明

- 项目入口：`app.py`
- 数据来源：`data/` 下的本地 JSON 模拟数据
- 数据库依赖：无
- OpenAI API 密钥：非必需
- 推荐提交内容：完整项目文件夹、运行截图、3 分钟演示录屏或课堂展示
- 推荐演示问题：
  - 我第一周不知道该做什么怎么办？
  - 我不敢频繁问导师怎么办？
  - 产品实习生如何准备需求评审？
  - 研发实习生遇到问题怎么向导师提问？
