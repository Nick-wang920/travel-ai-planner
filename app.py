
from dotenv import load_dotenv
load_dotenv()
import os
import streamlit as st
from anthropic import Anthropic

# ── Page config ────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="旅遊 AI Planner",
    page_icon="✈️",
    layout="centered",
)

st.markdown("""
<style>
    .stButton > button {
        width: 100%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        font-size: 1.05rem;
        font-weight: 600;
    }
    .stButton > button:hover { opacity: 0.88; }
</style>
""", unsafe_allow_html=True)


# ── LLM: prompt builder ────────────────────────────────────────────────────

def build_prompt(destination: str, days: int, budget: str,
                 interests: str, travel_style: str) -> str:
    """
    設計穩定輸出固定五段格式的 prompt：
    Trip Summary / Day N / Budget Allocation / Travel Tips
    """
    day_placeholders = "\n".join(
        f"### Day {d}\n- Morning: ...\n- Afternoon: ...\n- Evening: ..."
        for d in range(1, days + 1)
    )

    return f"""You are an expert travel planner. Create a detailed {days}-day itinerary based on the information below.

**Travel Details:**
- Destination: {destination}
- Duration: {days} days
- Total Budget: {budget}
- Interests: {interests if interests else "general sightseeing"}
- Travel Style: {travel_style}

**Output the plan in Traditional Chinese using EXACTLY this Markdown structure (do not add or remove sections):**

## Trip Summary
A 2–3 sentence overview of the trip theme, highlights, and what makes this itinerary special.

## Day 1
**Morning** — [specific activity, venue name, estimated duration]
**Afternoon** — [specific activity, venue name, estimated duration]
**Evening** — [dinner recommendation + optional night activity]

(Repeat the Day N block for each day up to Day {days}. Each day must have Morning / Afternoon / Evening.)

## Budget Allocation
Present as a Markdown table with columns: 項目 | 預估金額 | 說明
Include: 住宿, 餐飲, 交通, 門票/活動, 購物, 緊急備用金
The amounts must sum to approximately {budget}.

## Travel Tips
A numbered list of 5–7 practical tips covering: transportation, local customs, safety, packing, and money.

---
Rules:
- Use Traditional Chinese throughout.
- Be specific: name real venues, dishes, and transport lines where possible.
- Keep each Day section roughly equal in length.
- Do NOT add any sections beyond the five listed above.
"""


# ── LLM: API call with streaming ──────────────────────────────────────────

def get_client() -> Anthropic:
    api_key = os.getenv("ANTHROPIC_API_KEY", "")
    if not api_key:
        st.error("未偵測到 ANTHROPIC_API_KEY。請在 .env 檔案或環境變數中設定後重啟應用。")
        st.stop()
    return Anthropic(api_key=api_key)


def stream_itinerary(prompt: str) -> str:
    """串流呼叫 Claude API，即時顯示輸出，回傳完整文字。"""
    client = get_client()
    result = ""
    placeholder = st.empty()

    with client.messages.stream(
        model="claude-opus-4-6",
        max_tokens=4096,
        messages=[{"role": "user", "content": prompt}],
    ) as stream:
        for chunk in stream.text_stream:
            result += chunk
            placeholder.markdown(result + "▌")

    placeholder.empty()
    return result


def generate_itinerary(destination: str, days: int, budget: str,
                       interests: str, travel_style: str) -> str:
    """主入口：組 prompt → 呼叫 LLM → 回傳行程文字。"""
    prompt = build_prompt(destination, days, budget, interests, travel_style)
    return stream_itinerary(prompt)


# ── UI ─────────────────────────────────────────────────────────────────────

st.title("✈️ 旅遊 AI Planner")
st.caption("填入旅遊資訊，由 Claude AI 產生完整行程規劃")
st.divider()

col1, col2 = st.columns(2)

with col1:
    destination = st.text_input("目的地 *", placeholder="例：日本東京")
    days = st.number_input("旅遊天數", min_value=1, max_value=30, value=5)
    budget = st.text_input("總預算 *", placeholder="例：NT$50,000")

with col2:
    interests = st.text_input("興趣愛好", placeholder="例：美食、歷史、購物")
    travel_style = st.selectbox(
        "旅遊風格",
        ["輕鬆悠閒", "深度文化", "冒險戶外", "美食探索", "購物血拼", "親子家庭"],
    )

st.divider()

if st.button("🗺️ 產生旅遊行程"):
    if not destination.strip():
        st.warning("請填寫目的地！")
    elif not budget.strip():
        st.warning("請填寫總預算！")
    else:
        with st.spinner("Claude 正在規劃你的專屬行程..."):
            itinerary = generate_itinerary(destination, int(days), budget, interests, travel_style)

        if itinerary:
            st.markdown(itinerary)
            st.divider()
            st.download_button(
                label="📥 下載行程（Markdown）",
                data=itinerary,
                file_name=f"{destination}_{days}天行程.md",
                mime="text/markdown",
            )
