from .database_utils import get_connection

class Author:
    def __init__(self, name, id=None):
        if not isinstance(name, str) or len(name.strip()) == 0:
            raise ValueError("Author name must be a non-empty string.")
        self._name = name.strip()
        self.id = id

    @property
    def name(self):
        return self._name

    def save(self):
        with get_connection() as conn:
            cursor = conn.cursor()
            if self.id is None:
                cursor.execute("INSERT INTO authors (name) VALUES (?)", (self.name,))
                self.id = cursor.lastrowid
            else:
                cursor.execute("UPDATE authors SET name = ? WHERE id = ?", (self.name, self.id))
            conn.commit()

    @classmethod
    def find_by_id(cls, author_id):
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, name FROM authors WHERE id = ?", (author_id,))
            row = cursor.fetchone()
            return cls.new_from_db(row)

    @classmethod
    def new_from_db(cls, row):
        if row is None:
            return None
        id, name = row
        return cls(name=name, id=id)

    def articles(self):
        from .article import Article  # Delayed import to prevent circular dependency
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, title, author_id, magazine_id FROM articles WHERE author_id = ?", (self.id,))
            rows = cursor.fetchall()
            return [Article.new_from_db(row) for row in rows]

    def magazines(self):
        from .magazine import Magazine  # Delayed import to prevent circular dependency
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT DISTINCT m.id, m.name, m.category
                FROM magazines m
                JOIN articles a ON m.id = a.magazine_id
                WHERE a.author_id = ?
            """, (self.id,))
            rows = cursor.fetchall()
            return [Magazine.new_from_db(row) for row in rows]

    # Phase 4: Add article to a magazine
    def add_article(self, magazine, title):
        from .article import Article
        if self.id is None or magazine.id is None:
            raise ValueError("Both author and magazine must be saved before adding an article.")
        article = Article(title=title, author=self, magazine=magazine)
        article.save()
        return article

    # Phase 4: Get unique categories of magazines the author has written for
    def topic_areas(self):
        categories = set()
        for magazine in self.magazines():
            categories.add(magazine.category)
        return list(categories)
