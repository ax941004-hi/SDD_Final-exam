"""組員 3：使用假的 AI 測試標記已售出流程。"""

import ai_service
import service


def test_mark_sold_flow(tmp_path):
    db = str(tmp_path / "test.db")
    assert service.mark_sold(99, db_path=db) == "找不到 99 號刊登。"

    service.create_listing(
        "管理學，賣 150 元",
        ai_func=ai_service.fake_analyze_listing,
        db_path=db,
    )
    assert service.mark_sold(1, db_path=db) == "1 號已標記為售出。"
    assert service.mark_sold(1, db_path=db) == "1 號已經售出了。"

    rows, msg = service.query_listings("管理", db_path=db)
    assert rows == []
    assert msg == "目前沒有符合的二手書。"
