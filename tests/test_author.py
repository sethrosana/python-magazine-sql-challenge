import pytest
from lib.author import Author

def test_create_author_and_save():
    author = Author("Alice Writer")
    author.save()
    assert author.id is not None

def test_find_author_by_id():
    author = Author("Find Me")
    author.save()
    found = Author.find_by_id(author.id)
    assert found is not None
    assert found.name == "Find Me"

def test_invalid_author_name_raises():
    with pytest.raises(ValueError):
        Author("")

def test_author_name_property_is_read_only():
    author = Author("No Change")
    with pytest.raises(AttributeError):
        author.name = "New Name"

