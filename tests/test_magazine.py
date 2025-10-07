import pytest
from lib.magazine import Magazine

def test_create_magazine_and_save():
    mag = Magazine("Cool Mag", "Tech")
    mag.save()
    assert mag.id is not None

def test_find_magazine_by_id():
    mag = Magazine("History Mag", "History")
    mag.save()
    found = Magazine.find_by_id(mag.id)
    assert found.name == "History Mag"
    assert found.category == "History"

def test_invalid_magazine_name_and_category():
    with pytest.raises(ValueError):
        Magazine("", "Science")

    with pytest.raises(ValueError):
        Magazine("Science Times", "")
