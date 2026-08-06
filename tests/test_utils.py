import pytest

from gnu_comic_translator.errors import ValidationError
from gnu_comic_translator.utils import natural_key, parse_page_selection


def test_natural_key_orders_numbers() -> None:
    values = ["10.png", "2.png", "1.png"]
    assert sorted(values, key=natural_key) == ["1.png", "2.png", "10.png"]


def test_parse_page_selection() -> None:
    assert parse_page_selection("1,3-5,8-", 10) == [1, 3, 4, 5, 8, 9, 10]
    assert parse_page_selection(None, 3) == [1, 2, 3]


def test_parse_page_selection_rejects_invalid() -> None:
    with pytest.raises(ValidationError):
        parse_page_selection("0,4", 3)
