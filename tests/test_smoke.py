import config


def test_smoke_config():
    assert config.MIN_PRICE == 1
    assert config.MAX_PRICE == 2000
    assert config.MAX_DESCRIPTION_LENGTH == 200
    for category in ("物理", "經濟", "語文", "設計"):
        assert category in config.CATEGORIES
