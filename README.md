# 协作沟通Agent - 赛题方向B

基于小米mimo的智能选品决策多角色分析系统。

## 功能特点

- **真正的AI推理** - 使用小米mimo大模型，不是规则模拟
- **7角色视角分析** - 运营/市场/财务/商品/供应链/数据/客服
- **决策矩阵量化** - 将定性分析转化为可量化评分
- **分歧预测** - 识别角色间的潜在冲突
- **共识路径** - 生成分步骤的共识形成路径
- **可视化界面** - Streamlit Web界面，支持在线演示

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 运行

```bash
streamlit run app.py
```

### 3. 部署到Streamlit Cloud

1. 将代码推送到GitHub
2. 访问 [share.streamlit.io](https://share.streamlit.io)
3. 连接GitHub仓库
4. 在Settings > Secrets中配置：
   ```
   MIMO_API_KEY = "your_api_key"
   MIMO_BASE_URL = "https://token-plan-sgp.xiaomimimo.com/v1"
   MIMO_MODEL = "mimo-v2.5-pro"
   ```

## 技术架构

```
用户输入选品提案
       ↓
   小米mimo API
       ↓
   多角色视角分析
       ↓
   结构化输出（JSON）
       ↓
   Streamlit可视化展示
```

## 输出示例

输入：`"建议主推A款项链，因为小红书声量高"`

输出：
- 各角色的关注点、顾虑、待解答问题
- 决策矩阵评分
- 潜在分歧点及调解策略
- 共识形成路径
- 行动建议

## 文件结构

```
decision-collaboration-agent/
├── app.py              # 主应用（单文件）
├── requirements.txt    # 依赖
├── .gitignore         # Git忽略文件
├── .streamlit/
│   └── secrets.toml   # API配置（本地开发用）
└── README.md          # 说明文档
```

## 赛题说明

**核心任务**：设计一个协作沟通Agent，支持跨角色团队在选品决策中的讨论与共识形成。

**创新点**：
1. 使用LLM进行真正的多角色推理，而非关键词匹配
2. 决策矩阵量化，支持数据驱动决策
3. 分歧预测与调解策略生成
4. 可在线演示的Web应用
