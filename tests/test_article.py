import pytest
from lib.author import Author
from lib.magazine import Magazine
from lib.article import Article

def test_create_article_and_save():
    author = Author("Article Author")
    author.save()
    mag = Magazine("Article Mag", "Business")
    mag.save()

    article = Article("How to Start a Business", author, mag)
    article.save()

    assert article.id is not None
    assert article.title == "How to Start a Business"

def test_article_requires_valid_author_and_magazine():
    with pytest.raises(ValueError):
        Article("", "not_author", "not_mag")

    with pytest.raises(TypeError):
        Article("Valid Title", "not_author_obj", None)

def test_find_article_by_id():
    author = Author("Finder Author")
    author.save()
    mag = Magazine("Finder Mag", "Science")
    mag.save()

    article = Article("Dark Matter", author, mag)
    article.save()

    found = Article.find_by_id(article.id)
    assert found.title == "Dark Matter"
    assert found.author.name == "Finder Author"
    assert found.magazine.name == "Finder Mag"
