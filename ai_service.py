"""AI 呼叫與解讀層：讀取 API key、呼叫 Groq、解析回覆，並提供假的 AI 供測試使用。"""

import os
import re
from dotenv import load_dotenv

import config

load_dotenv()


class AIServiceError(Exception):
    """AI 呼叫或回應失敗時拋出的例外。"""


def build_system_prompt() -> str:
    categories_text = "、".join(config.CATEGORIES)
    conditions_text = "、".join(config.CONDITIONS)
    return (
        "你是二手教科書刊登資料擷取助手。"
        "請根據使用者輸入的刊登描述，只輸出一行文字，不要加任何解釋、標題或換行。"
        "輸出格式為四個欄位，並使用半形直線符號 | 隔開：\n"
        "書名|類別|書況|價格\n"
        f"類別只能從以下選擇，不確定就填「{config.UNKNOWN_VALUE}」：{categories_text}\n"
        f"書況只能從以下選擇，不確定就填「{config.UNKNOWN_VALUE}」：{conditions_text}\n"
        f"書名不確定就填「{config.UNKNOWN_VALUE}」。\n"
        "價格請填整數（不含元或符號），描述中沒有寫價格時，價格寫 0。\n"
        "範例：微積分|數學|良好|300"
    )


def call_groq(description: str) -> str:
    """呼叫 Groq API 並回傳原始單行文字回覆。"""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise AIServiceError("缺少 GROQ_API_KEY 環境變數。")

    try:
        from groq import Groq

        client = Groq(api_key=api_key)
        response = client.chat.completions.create(
            model=config.GROQ_MODEL,
            messages=[
                {"role": "system", "content": build_system_prompt()},
                {"role": "user", "content": description},
            ],
            temperature=0,
        )
        content = response.choices[0].message.content
        if not content or not content.strip():
            raise AIServiceError("AI 回覆為空。")
        return content.strip()
    except AIServiceError:
        raise
    except Exception as exc:
        raise AIServiceError(f"Groq API 呼叫失敗：{exc}") from exc


def parse_ai_response(raw_text: str) -> dict:
    """將「書名|類別|書況|價格」格式回覆整理為欄位字典。"""
    if not raw_text or not isinstance(raw_text, str):
        raise AIServiceError("AI 回覆格式無效。")

    first_line = raw_text.strip().splitlines()[0].strip()
    parts = [part.strip() for part in first_line.split("|")]
    if len(parts) != 4:
        raise AIServiceError(f"AI 回覆欄位數量錯誤：{first_line}")

    raw_title, raw_category, raw_condition, raw_price = parts

    title = raw_title if raw_title and raw_title != config.UNKNOWN_VALUE else config.UNKNOWN_VALUE
    category = raw_category if raw_category in config.CATEGORIES else config.UNKNOWN_VALUE
    condition = raw_condition if raw_condition in config.CONDITIONS else config.UNKNOWN_VALUE

    return {
        "title": title,
        "category": category,
        "condition": condition,
        "price": raw_price,
    }


def analyze_listing(description: str) -> dict:
    """使用真實 Groq AI 分析刊登描述。"""
    raw_reply = call_groq(description)
    return parse_ai_response(raw_reply)


def fake_ai_reply(description: str) -> str:
    """假的 AI 回覆函式（不連網），回傳「書名|類別|書況|價格」。"""
    text = (description or "").strip()

    # 偵測類別
    detected_category = config.UNKNOWN_VALUE
    for category in config.CATEGORIES:
        if category in text:
            detected_category = category
            break

    keyword_category_map = {
        "微積分": "數學",
        "線性代數": "數學",
        "統計": "數學",
        "python": "程式設計",
        "java": "程式設計",
        "程式": "程式設計",
        "管理": "管理",
        "行銷": "管理",
        "通識": "通識",
    }
    if detected_category == config.UNKNOWN_VALUE:
        lower_text = text.lower()
        for keyword, category in keyword_category_map.items():
            if keyword in lower_text and category in config.CATEGORIES:
                detected_category = category
                break

    # 偵測書況
    detected_condition = config.UNKNOWN_VALUE
    if any(word in text for word in ("全新", "未拆", "十成新")):
        detected_condition = "全新"
    elif any(word in text for word in ("八成新", "九成新", "良好", "很新")):
        detected_condition = "良好"
    elif any(word in text for word in ("普通", "五成新", "六成新", "七成新", "舊", "筆記")):
        detected_condition = "普通"

    # 偵測價格
    price_match = re.search(r"(-?\d+(?:\.\d+)?)\s*元", text)
    if not price_match:
        price_match = re.search(r"(-?\d+(?:\.\d+)?)", text)
    detected_price = price_match.group(1) if price_match else "0"

    # 簡易推斷書名：取前段文字並移除價格與常見詞
    title = re.sub(r"賣\s*-?\d+(?:\.\d+)?\s*元?", "", text)
    title = re.sub(r"-?\d+(?:\.\d+)?\s*元?", "", title)
    title = re.sub(r"[，,。!！?？].*", "", title).strip()
    title = title if title else config.UNKNOWN_VALUE

    return f"{title}|{detected_category}|{detected_condition}|{detected_price}"


def fake_analyze_listing(description: str) -> dict:
    """使用假的 AI 分析刊登描述並走相同解讀流程。"""
    raw_reply = fake_ai_reply(description)
    return parse_ai_response(raw_reply)
