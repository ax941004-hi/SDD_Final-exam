"""應用邏輯層：商業規則檢查、預設值、排序規則與訊息組裝。"""

import re
from typing import Callable, Optional

import ai_service
import config
import database


def initialize_system(db_path: Optional[str] = None) -> None:
    """初始化資料庫。"""
    database.init_db(db_path=db_path)


def _parse_valid_price(raw_price) -> Optional[int]:
    """檢查價格是否為 MIN_PRICE 到 MAX_PRICE 的整數，符合回傳整數，否則回傳 None。"""
    if isinstance(raw_price, bool) or raw_price is None:
        return None
    if isinstance(raw_price, int):
        value = raw_price
    elif isinstance(raw_price, str):
        text = raw_price.strip()
        if not re.fullmatch(r"\d+", text):
            return None
        value = int(text)
    else:
        return None

    if config.MIN_PRICE <= value <= config.MAX_PRICE:
        return value
    return None


def create_listing(
    description: str,
    ai_func: Optional[Callable[[str], dict]] = None,
    db_path: Optional[str] = None,
) -> str:
    """檢查刊登內容、呼叫 AI 解讀並存進資料庫，回傳畫面訊息。"""
    text = (description or "").strip()

    if not text:
        return "請輸入刊登內容。"

    if len(text) > config.MAX_DESCRIPTION_LENGTH:
        return f"描述太長，請在 {config.MAX_DESCRIPTION_LENGTH} 字以內。"

    analyzer = ai_func or ai_service.analyze_listing
    try:
        parsed = analyzer(text)
    except Exception:
        return "AI 暫時無法回應，請稍後再試。"

    title = str(parsed.get("title", "")).strip()
    if not title or title == config.UNKNOWN_VALUE:
        return "請寫出書名。"

    category = str(parsed.get("category", "")).strip()
    if not category or category == config.UNKNOWN_VALUE or category not in config.CATEGORIES:
        return "請說明是哪一類的書（例如：程式設計、數學、管理）。"

    price = _parse_valid_price(parsed.get("price"))
    if price is None:
        return f"請寫出 {config.MIN_PRICE} 到 {config.MAX_PRICE} 元的價格。"

    condition = str(parsed.get("condition", "")).strip()
    if not condition or condition == config.UNKNOWN_VALUE or condition not in config.CONDITIONS:
        condition = config.DEFAULT_CONDITION

    database.init_db(db_path=db_path)
    listing_id = database.insert_listing(
        description=text,
        title=title,
        category=category,
        condition=condition,
        price=price,
        db_path=db_path,
    )
    return f"已刊登 {listing_id} 號：{title}（{category}，{condition}，{price} 元）。請於 7 天內與買家面交。"

def query_listings(
    selected_category: str = config.FILTER_ALL,
    db_path: Optional[str] = None,
) -> tuple[list[list], str]:
    """查詢未售出的二手書，依價格由低到高、同價依編號由小到大排序。"""
    database.init_db(db_path=db_path)

    category_filter = None if selected_category == config.FILTER_ALL else selected_category
    rows = database.get_unsold_listings(category=category_filter, db_path=db_path)

    if not rows:
        return [], "目前沒有符合的二手書。"

    sorted_rows = sorted(rows, key=lambda item: (item["price"], item["id"]))
    table = [
        [
            item["id"],
            item["title"],
            item["category"],
            item["condition"],
            item["price"],
            item["description"],
        ]
        for item in sorted_rows
    ]
    return table, f"共找到 {len(table)} 本符合的二手書。"


def mark_sold(
    listing_id,
    db_path: Optional[str] = None,
) -> str:
    """將指定編號的刊登標記為已售出，回傳畫面訊息。"""
    database.init_db(db_path=db_path)

    if isinstance(listing_id, bool) or listing_id is None:
        return "找不到 0 號刊登。"

    try:
        target_id = int(listing_id)
    except (ValueError, TypeError):
        return f"找不到 {listing_id} 號刊登。"

    record = database.get_listing_by_id(target_id, db_path=db_path)
    if record is None:
        return f"找不到 {target_id} 號刊登。"

    if record["is_sold"]:
        return f"{target_id} 號已經售出了。"

    database.mark_listing_sold(target_id, db_path=db_path)
    return f"{target_id} 號已標記為售出。"
