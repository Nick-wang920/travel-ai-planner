# ✈️ 旅遊 AI Planner

用 Python + Streamlit 打造的 AI 旅遊行程規劃工具，由 Claude AI 驅動。

## 功能

- 輸入目的地、天數、預算、興趣、旅遊風格
- 一鍵產生完整每日行程
- 包含預算分配、交通建議、注意事項
- 支援下載行程（Markdown 格式）
- 無 API Key 時自動切換 Mock 模式

## 快速開始

### 1. 安裝依賴

```bash
pip install -r requirements.txt
```

### 2. 設定 API Key

```bash
cp .env.example .env
# 編輯 .env，填入你的 Anthropic API Key
```

或直接設定環境變數：

```bash
export ANTHROPIC_API_KEY=sk-ant-xxx...
```

### 3. 啟動應用

```bash
streamlit run app.py
```

瀏覽器開啟 http://localhost:8501

## 專案結構

```
travel-ai-planner/
├── app.py              # 主程式
├── requirements.txt    # 套件依賴
├── .env.example        # 環境變數範例
└── README.md
```

## 取得 API Key

前往 [Anthropic Console](https://console.anthropic.com/) 註冊並取得 API Key。

## Mock 模式

未設定 `ANTHROPIC_API_KEY` 時，應用會自動使用 Mock 模式，顯示示範行程，方便開發測試。
