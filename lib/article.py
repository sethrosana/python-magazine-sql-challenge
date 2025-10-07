from .database_utils import get_connection
from .author import Author

class Article:
    def __init__(self, title, author, magazine, id=None):
        if not isinstance(title, str) or len(title.strip()) == 0:
            raise ValueError("Title must be a non-empty string.")
        if not isinstance(author, Author):
            raise TypeError("Author must be an Author instance.")
        
        # Delay import of Magazine to avoid circular import
        from .magazine import Magazine  
        if not isinstance(magazine, Magazine):
            raise TypeError("Magazine must be a Magazine instance.")
        
        self.title = title.strip()
        self.author = author
        self.magazine = magazine
        self.id = id

    @classmethod
    def new_from_db(cls, row):
        if row is None:
            return None
        id, title, author_id, magazine_id = row
        
        from .author import Author
        from .magazine import Magazine
        
        author = Author.find_by_id(author_id)
        magazine = Magazine.find_by_id(magazine_id)
        return cls(title=title, author=author, magazine=magazine, id=id)

    @classmethod
    def find_by_id(cls, article_id):
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, title, author_id, magazine_id FROM articles WHERE id = ?", (article_id,))
            row = cursor.fetchone()
            return cls.new_from_db(row)

    def save(self):
        with get_connection() as conn:
            cursor = conn.cursor()
            if self.id is None:
                cursor.execute(
                    "INSERT INTO articles (title, author_id, magazine_id) VALUES (?, ?, ?)",
                    (self.title, self.author.id, self.magazine.id),
                )
                self.id = cursor.lastrowid
            else:
                cursor.execute(
                    "UPDATE articles SET title = ?, author_id = ?, magazine_id = ? WHERE id = ?",
                    (self.title, self.author.id, self.magazine.id, self.id),
                )
            conn.commit()
