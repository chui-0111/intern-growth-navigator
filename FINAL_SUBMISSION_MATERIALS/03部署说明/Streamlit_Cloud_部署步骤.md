# Streamlit Community Cloud 部署步骤

## 1. 推送项目到 GitHub

1. 在 GitHub 创建一个新仓库。
2. 将 `intern-growth-navigator` 项目文件提交到该仓库。
3. 确认仓库中包含 `app.py`、`requirements.txt`、`data/` 和 `services/`。
4. 不要上传真实 API 密钥或 `.streamlit/secrets.toml`。

## 2. 创建 Streamlit 应用

1. 打开 [Streamlit Community Cloud](https://share.streamlit.io) 并登录。
2. 点击 **Create app** 或 **New app**。
3. 选择刚才推送的 GitHub 仓库和对应分支。
4. Main file path 选择 `app.py`。
5. 点击 **Deploy**。

## 3. 无 OpenAI API 密钥部署

1. 不配置 `OPENAI_API_KEY`，直接完成部署。
2. 打开部署后的应用。
3. 进入“AI 能量问答站”，输入：`我不敢频繁问导师怎么办？`
4. 确认页面显示“本地模拟 AI”，并能返回结构化建议。
5. 检查五个页面均能打开，HR 优先支持名单能显示。

## 4. 获取公网链接

部署成功后，从浏览器地址栏复制最终 Streamlit 公网 URL，格式通常为：

```text
https://your-app-name.streamlit.app
```

将该链接填写到课程作业的 Demo 链接栏。当前项目尚未实际完成 Streamlit Cloud 部署，公网链接仍需手动创建。
