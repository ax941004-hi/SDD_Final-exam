"""組員 3：使用假的 AI 測試查詢篩選與排序規則。"""

import ai_service
import service


def test_query_filter_and_sort(tmp_path):
    db = str(tmp_path / "test.db")
    service.create_listing(
        "微積分課本八成新，賣 400 元",
        ai_func=ai_service.fake_analyze_listing,
        db_path=db,
    )
    service.create_listing(
        "線性代數，賣 200 元",
        ai_func=ai_service.fake_analyze_listing,
        db_path=db,
    )
    service.create_listing(
        "Python入門，賣 200 元",
        ai_func=ai_service.fake_analyze_listing,
        db_path=db,
    )

    all_rows, _ = service.query_listings("全部", db_path=db)
    assert [row[0] for row in all_rows] == [2, 3, 1]

    math_rows, _ = service.query_listings("數學", db_path=db)
    assert [row[0] for row in math_rows] == [2, 1]

    empty_rows, msg = service.query_listings("通識", db_path=db)
    assert empty_rows == []
    assert msg == "目前沒有符合的二手書。"
