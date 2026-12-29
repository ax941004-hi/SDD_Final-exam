"""任務 6：使用假的 AI 測試刊登、查詢排序與標記售出流程。"""

import ai_service
import service


def test_create_listing_success(tmp_path):
    db = str(tmp_path / "test.db")
    msg = service.create_listing(
        "微積分課本八成新，賣 300 元",
        ai_func=ai_service.fake_analyze_listing,
        db_path=db,
    )
    assert msg.startswith("已刊登 1 號：")
    assert "數學" in msg
    assert "良好" in msg
    assert "300 元" in msg
    assert msg.endswith("請於 7 天內與買家面交。")


def test_create_listing_blank_and_too_long(tmp_path):
    db = str(tmp_path / "test.db")
    assert (
        service.create_listing("   ", ai_func=ai_service.fake_analyze_listing, db_path=db)
        == "請輸入刊登內容。"
    )
    assert (
        service.create_listing("a" * 201, ai_func=ai_service.fake_analyze_listing, db_path=db)
        == "描述太長，請在 200 字以內。"
    )


def test_create_listing_unknown_condition_defaults_normal(tmp_path):
    db = str(tmp_path / "test.db")
    msg = service.create_listing(
        "線性代數，賣 250 元",
        ai_func=ai_service.fake_analyze_listing,
        db_path=db,
    )
    assert "普通" in msg


def test_create_listing_invalid_price_and_ai_failure(tmp_path):
    db = str(tmp_path / "test.db")
    assert (
        service.create_listing(
            "微積分課本",
            ai_func=ai_service.fake_analyze_listing,
            db_path=db,
        )
        == "請寫出 1 到 2000 元的價格。"
    )

    def broken_ai(_text):
        raise RuntimeError("AI down")

    assert (
        service.create_listing("微積分課本 300 元", ai_func=broken_ai, db_path=db)
        == "AI 暫時無法回應，請稍後再試。"
    )


def test_query_sorting_and_mark_sold(tmp_path):
    db = str(tmp_path / "test.db")
    service.create_listing("微積分課本八成新，賣 300 元", ai_func=ai_service.fake_analyze_listing, db_path=db)
    service.create_listing("線性代數，賣 200 元", ai_func=ai_service.fake_analyze_listing, db_path=db)
    service.create_listing("Python入門，賣 200 元", ai_func=ai_service.fake_analyze_listing, db_path=db)

    rows, _ = service.query_listings("全部", db_path=db)
    assert [row[0] for row in rows] == [2, 3, 1]

    empty_rows, empty_msg = service.query_listings("通識", db_path=db)
    assert empty_rows == []
    assert empty_msg == "目前沒有符合的二手書。"

    assert service.mark_sold(99, db_path=db) == "找不到 99 號刊登。"
    assert service.mark_sold(1, db_path=db) == "1 號已標記為售出。"
    assert service.mark_sold(1, db_path=db) == "1 號已經售出了。"

    remaining, _ = service.query_listings("數學", db_path=db)
    assert [row[0] for row in remaining] == [2]
