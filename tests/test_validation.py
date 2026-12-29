"""組員 2：使用假的 AI 測試刊登欄位檢查與錯誤訊息。"""

import ai_service
import service


def test_validation_errors(tmp_path):
    db = str(tmp_path / "test.db")
    assert (
        service.create_listing("   ", ai_func=ai_service.fake_analyze_listing, db_path=db)
        == "請輸入刊登內容。"
    )
    assert (
        service.create_listing("字" * 201, ai_func=ai_service.fake_analyze_listing, db_path=db)
        == "描述太長，請在 200 字以內。"
    )
    assert (
        service.create_listing(
            "書",
            ai_func=lambda _: {
                "title": "未知",
                "category": "數學",
                "condition": "良好",
                "price": "300",
            },
            db_path=db,
        )
        == "請寫出書名。"
    )
    assert (
        service.create_listing(
            "書",
            ai_func=lambda _: {
                "title": "好書",
                "category": "未知",
                "condition": "良好",
                "price": "300",
            },
            db_path=db,
        )
        == "請說明是哪一類的書（例如：程式設計、數學、管理）。"
    )
    assert (
        service.create_listing(
            "書",
            ai_func=lambda _: {
                "title": "好書",
                "category": "數學",
                "condition": "良好",
                "price": "2001",
            },
            db_path=db,
        )
        == "請寫出 1 到 2000 元的價格。"
    )
