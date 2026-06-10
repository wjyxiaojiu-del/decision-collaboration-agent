"""
协作沟通Agent - 赛题方向B
基于小米mimo的智能选品决策分析系统
"""

import streamlit as st
import json
from openai import OpenAI

# ============================================================
# 配置
# ============================================================

try:
    API_KEY = st.secrets["MIMO_API_KEY"]
    BASE_URL = st.secrets.get("MIMO_BASE_URL", "https://token-plan-sgp.xiaomimimo.com/v1")
    MODEL = st.secrets.get("MIMO_MODEL", "mimo-v2.5-pro")
except Exception:
    API_KEY = "tp-si9ms333kjbtd1uy5vhcoqqgru9ecq5sjzwli8kk3fcrsygb"
    BASE_URL = "https://token-plan-sgp.xiaomimimo.com/v1"
    MODEL = "mimo-v2.5-pro"


# ============================================================
# Prompt
# ============================================================

SYSTEM_PROMPT = """电商选品分析师。分析提案，输出JSON。

角色：运营/市场/财务/商品/供应链/数据/客服

JSON：
{"summary":{"product":"商品","score":0.6},"roles":{"运营":{"stance":"支持","concern":"顾虑","action":"建议"},"市场":{...},"财务":{...},"商品":{...},"供应链":{...},"数据":{...},"客服":{...}},"matrix":{"品牌":0.5,"ROI":0.4,"库存":0.3,"执行":0.6,"差异":0.4,"total":0.45},"divergences":[{"a":"角色A","b":"角色B","issue":"分歧","fix":"调解"}],"consensus":[{"step":1,"do":"行动","who":"角色"}],"actions":["建议1","建议2"]}

只输出JSON。"""

USER_PROMPT_TEMPLATE = "{proposal}"


# ============================================================
# LLM 调用
# ============================================================

def call_llm(proposal: str) -> dict:
    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": USER_PROMPT_TEMPLATE.format(proposal=proposal)},
        ],
        temperature=0.7,
        max_tokens=8192,
    )
    content = response.choices[0].message.content
    return parse_json_response(content)


def parse_json_response(content: str) -> dict:
    import re
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        pass
    json_match = re.search(r'```json\s*([\s\S]*?)\s*```', content)
    if json_match:
        try:
            return json.loads(json_match.group(1))
        except json.JSONDecodeError:
            pass
    json_match = re.search(r'\{[\s\S]*\}', content)
    if json_match:
        json_str = json_match.group()
        json_str = re.sub(r',\s*}', '}', json_str)
        json_str = re.sub(r',\s*]', ']', json_str)
        try:
            return json.loads(json_str)
        except json.JSONDecodeError:
            pass
    raise ValueError("无法解析LLM输出，请重试")


# ============================================================
# 角色配置
# ============================================================

ROLES = {
    "运营": {"icon": "⚙️", "color": "#3370ff"},
    "市场": {"icon": "📢", "color": "#7c3aed"},
    "财务": {"icon": "💰", "color": "#059669"},
    "商品": {"icon": "📦", "color": "#d97706"},
    "供应链": {"icon": "🔗", "color": "#0891b2"},
    "数据": {"icon": "📊", "color": "#6366f1"},
    "客服": {"icon": "🎧", "color": "#ec4899"},
}

STANCE_COLORS = {
    "支持": "green",
    "谨慎": "orange",
    "中立": "gray",
    "反对": "red",
}


# ============================================================
# 渲染函数（纯Streamlit组件）
# ============================================================

def render_role_card(role_name: str, analysis: dict):
    role = ROLES.get(role_name, {"icon": "👤", "color": "#666"})
    stance = analysis.get("stance", "N/A")
    concern = analysis.get("concern", "")
    action = analysis.get("action", "")
    color = STANCE_COLORS.get(stance, "gray")

    with st.container(border=True):
        st.markdown(f"**{role['icon']} {role_name}** :{color}[{stance}]")
        st.caption(f"顾虑：{concern}")
        if action:
            st.info(f"建议：{action}")


def render_decision_matrix(matrix: dict):
    overall = matrix.get("total", 0)
    st.subheader("决策矩阵")
    for criterion, score in matrix.items():
        if criterion == "total":
            continue
        st.text(f"{criterion}  {score:.1f}")
        st.progress(score)
    color = "green" if overall >= 0.7 else "orange" if overall >= 0.5 else "red"
    st.markdown(f"**综合得分：** :{color}[{overall:.2f}]")


def render_divergences(divergences: list):
    if not divergences:
        return
    st.subheader(f"潜在分歧点 ({len(divergences)})")
    for div in divergences:
        with st.container(border=True):
            st.markdown(f"**{div.get('a', '')}** vs **{div.get('b', '')}**")
            st.write(div.get("issue", ""))
            st.success(f"调解：{div.get('fix', '')}")


def render_consensus_path(steps: list):
    if not steps:
        return
    st.subheader("共识形成路径")
    for step in steps:
        with st.container(border=True):
            st.markdown(f"**Step {step.get('step', '')}** - {step.get('who', '')}")
            st.write(step.get("do", ""))


def render_actions(actions: list):
    if not actions:
        return
    st.subheader("行动建议")
    for i, a in enumerate(actions, 1):
        st.markdown(f"{i}. {a}")


def generate_text_report(result: dict) -> str:
    lines = ["协作沟通Agent - 选品决策分析报告", "=" * 50]
    summary = result.get("summary", {})
    lines.append(f"\n商品: {summary.get('product', 'N/A')}")
    lines.append(f"决策得分: {summary.get('score', 0):.2f}")
    lines.append("\n各角色分析")
    lines.append("-" * 50)
    for role_name, analysis in result.get("roles", {}).items():
        lines.append(f"\n[{role_name}] 立场: {analysis.get('stance', 'N/A')}")
        lines.append(f"  顾虑: {analysis.get('concern', '')}")
        lines.append(f"  建议: {analysis.get('action', '')}")
    matrix = result.get("matrix", {})
    lines.append(f"\n决策得分: {matrix.get('total', 0):.2f}")
    for div in result.get("divergences", []):
        lines.append(f"\n分歧: {div.get('a', '')} vs {div.get('b', '')}")
        lines.append(f"  问题: {div.get('issue', '')}")
        lines.append(f"  调解: {div.get('fix', '')}")
    lines.append("\n共识路径")
    for step in result.get("consensus", []):
        lines.append(f"  {step.get('step')}. {step.get('do')} - {step.get('who', '')}")
    lines.append("\n行动建议")
    for action in result.get("actions", []):
        lines.append(f"  - {action}")
    return "\n".join(lines)


# ============================================================
# 主界面
# ============================================================

def main():
    st.set_page_config(
        page_title="协作沟通Agent",
        page_icon="📋",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    # 初始化session state
    if "proposal" not in st.session_state:
        st.session_state.proposal = ""
    if "result" not in st.session_state:
        st.session_state.result = None
    if "trigger_analysis" not in st.session_state:
        st.session_state.trigger_analysis = False

    # 侧边栏
    with st.sidebar:
        st.markdown("### 快速开始")
        examples = [
            ("简单提案", "建议主推A款项链，因为小红书声量高"),
            ("中等提案", "建议主推B款面膜，抖音直播转化率高，预计ROI可达4:1"),
            ("详细提案", "建议主推C款耳机，京东好评率98%，品质过硬，目标用户是18-35岁数码爱好者，需要确认库存深度"),
        ]
        for name, text in examples:
            if st.button(f"📝 {name}", use_container_width=True, key=f"btn_{name}"):
                st.session_state.proposal = text
                st.session_state.result = None
                st.session_state.trigger_analysis = True
                st.rerun()

        st.divider()
        st.markdown("### 7个角色")
        for name, role in ROLES.items():
            st.markdown(f"{role['icon']} {name}")

    # 主内容区
    col_input, col_result = st.columns([1, 2])

    with col_input:
        st.subheader("输入选品提案")
        proposal = st.text_area(
            "提案内容",
            value=st.session_state.proposal,
            height=120,
            placeholder="请输入选品提案...",
            label_visibility="collapsed",
            key="proposal_textarea",
        )

        analyze_clicked = st.button("🚀 开始分析", type="primary", use_container_width=True, key="analyze_btn")

        if analyze_clicked or st.session_state.trigger_analysis:
            current_proposal = proposal if not st.session_state.trigger_analysis else st.session_state.proposal
            st.session_state.trigger_analysis = False

            if not current_proposal.strip():
                st.warning("请输入选品提案")
            else:
                with st.spinner("AI 正在分析中..."):
                    try:
                        result = call_llm(current_proposal)
                        st.session_state.result = result
                        st.session_state.proposal = current_proposal
                        st.rerun()
                    except Exception as e:
                        st.error(f"分析失败: {e}")

    with col_result:
        if st.session_state.result is not None:
            result = st.session_state.result

            # 提案概览
            summary = result.get("summary", {})
            overall_score = summary.get("score", 0)
            c1, c2 = st.columns(2)
            c1.metric("商品", summary.get("product", "N/A"))
            color = "green" if overall_score >= 0.7 else "orange" if overall_score >= 0.5 else "red"
            c2.metric("决策得分", f"{overall_score:.2f}")

            # 各角色分析
            st.subheader("各角色视角分析")
            roles = result.get("roles", {})
            cols = st.columns(3)
            for i, (role_name, analysis) in enumerate(roles.items()):
                with cols[i % 3]:
                    render_role_card(role_name, analysis)

            # 决策矩阵
            matrix = result.get("matrix", {})
            render_decision_matrix(matrix)

            # 分歧点
            divergences = result.get("divergences", [])
            render_divergences(divergences)

            # 共识路径
            consensus_path = result.get("consensus", [])
            render_consensus_path(consensus_path)

            # 行动建议
            actions = result.get("actions", [])
            render_actions(actions)

            # 导出
            st.divider()
            col1, col2 = st.columns(2)
            with col1:
                st.download_button(
                    "📥 导出 JSON",
                    data=json.dumps(result, ensure_ascii=False, indent=2),
                    file_name="analysis.json",
                    mime="application/json",
                    use_container_width=True,
                )
            with col2:
                st.download_button(
                    "📥 导出报告",
                    data=generate_text_report(result),
                    file_name="analysis.txt",
                    mime="text/plain",
                    use_container_width=True,
                )
        else:
            st.info("📋 请输入选品提案开始分析，AI 将从 7 个角色视角进行深度分析")


if __name__ == "__main__":
    main()
