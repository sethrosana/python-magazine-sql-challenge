import ipdb
from lib.database_utils import create_tables
from lib.author import Author
from lib.magazine import Magazine
from lib.article import Article

def main():
    # Setup DB schema
    create_tables()
    print("Database tables created.")

    # Create and save an Author
    author = Author("Jane Doe")
    author.save()
    print(f"Author saved: id={author.id}, name={author.name}")

    # Create and save a Magazine
    mag = Magazine("Tech Today", "Technology")
    mag.save()
    print(f"Magazine saved: id={mag.id}, name={mag.name}, category={mag.category}")

    # Create and save an Article
    article = Article("The Future of AI", author, mag)
    article.save()
    print(f"Article saved: id={article.id}, title={article.title}")

    # Retrieve and print author's articles
    articles = author.articles()
    print(f"Author '{author.name}' articles:")
    for art in articles:
        print(f" - {art.title} (Magazine: {art.magazine.name})")

    # Retrieve and print magazine's contributors
    contributors = mag.contributing_authors()
    print(f"Magazine '{mag.name}' contributors:")
    for contrib in contributors:
        print(f" - {contrib.name}")

    # Start an interactive debug session to explore objects and DB
    print("\nStarting interactive debug session (ipdb)...")
    ipdb.set_trace()

if __name__ == "__main__":
    main()
