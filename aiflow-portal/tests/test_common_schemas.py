from app.schemas.common import Page


def test_page_wraps_items_and_limit():
    page = Page[int](items=[1, 2], limit=50)

    assert page.items == [1, 2]
    assert page.limit == 50
    assert page.count == 2
