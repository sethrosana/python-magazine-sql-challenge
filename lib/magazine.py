from .database_utils import get_connection

class Magazine:
    def __init__(self, name, category, id=None):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Name must be a non-empty string.")
        if not isinstance(category, str) or not category.strip():
            raise ValueError("Category must be a non-empty string.")

        self.name = name.strip()
        self.category = category.strip()
        self.id = id

    @classmethod
    def new_from_db(cls, row):
        if row is None:
            return None
        id, name, category = row
        return cls(name=name, category=category, id=id)

    @classmethod
    def find_by_id(cls, magazine_id):
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, name, category FROM magazines WHERE id = ?", (magazine_id,))
            row = cursor.fetchone()
            return cls.new_from_db(row)

    def save(self):
        with get_connection() as conn:
            cursor = conn.cursor()
            if self.id is None:
                cursor.execute(
                    "INSERT INTO magazines (name, category) VALUES (?, ?)",
                    (self.name, self.category)
                )
                self.id = cursor.lastrowid
            else:
                cursor.execute(
                    "UPDATE magazines SET name = ?, category = ? WHERE id = ?",
                    (self.name, self.category, self.id)
                )
            conn.commit()

    def articles(self):
        from .article import Article  # lazy import to avoid circular imports
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, title, author_id, magazine_id FROM articles WHERE magazine_id = ?",
                (self.id,)
            )
            rows = cursor.fetchall()
            return [Article.new_from_db(row) for row in rows]

    def authors(self):
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT DISTINCT a.id, a.name
                FROM authors a
                JOIN articles ar ON a.id = ar.author_id
                WHERE ar.magazine_id = ?
            """, (self.id,))
            rows = cursor.fetchall()

        from .author import Author  # lazy import here too
        return [Author.new_from_db(row) for row in rows]

    # Phase 4: Get titles of all articles in the magazine
    def article_titles(self):
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT title FROM articles WHERE magazine_id = ?", (self.id,))
            rows = cursor.fetchall()
        return [row[0] for row in rows]

    # Phase 4: Authors with more than 2 articles in this magazine
    def contributing_authors(self):
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT a.id, a.name
                FROM authors a
                JOIN articles ar ON a.id = ar.author_id
                WHERE ar.magazine_id = ?
                GROUP BY a.id
                HAVING COUNT(ar.id) > 2
            """, (self.id,))
            rows = cursor.fetchall()
        from .author import Author
        return [Author.new_from_db(row) for row in rows]

    # Phase 4 Bonus: Find the magazine with the most articles (class method)
    @classmethod
    def top_publisher(cls):
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT m.id, m.name, m.category, COUNT(a.id) AS article_count
                FROM magazines m
                LEFT JOIN articles a ON m.id = a.magazine_id
                GROUP BY m.id
                ORDER BY article_count DESC
                LIMIT 1
            """)
            row = cursor.fetchone()
        if row is None:
            return None
        id, name, category, _ = row
        return cls(name=name, category=category, id=id)
