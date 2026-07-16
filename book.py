"""
book.py
--------
Defines the Book class for the Digital Library Management System.

Demonstrates ENCAPSULATION: all internal fields are private
(prefixed with a single underscore) and only exposed through
controlled getters/properties and methods.
"""


class Book:
    """Represents a single book title held by the library."""

    def __init__(self, book_id: str, title: str, author: str, total_copies: int):
        self._book_id = book_id
        self._title = title
        self._author = author
        self._total_copies = int(total_copies)
        self._available_copies = int(total_copies)

    # ---------- Properties (controlled read access) ----------
    @property
    def book_id(self) -> str:
        return self._book_id

    @property
    def title(self) -> str:
        return self._title

    @property
    def author(self) -> str:
        return self._author

    @property
    def total_copies(self) -> int:
        return self._total_copies

    @property
    def available_copies(self) -> int:
        return self._available_copies

    # ---------- Behaviour ----------
    def is_available(self) -> bool:
        """Check whether at least one copy is available to borrow."""
        return self._available_copies > 0

    def add_copies(self, count: int) -> None:
        """Increase total & available copies (e.g. library buys more books)."""
        if count <= 0:
            raise ValueError("Number of copies to add must be positive.")
        self._total_copies += count
        self._available_copies += count

    def borrow_copy(self) -> None:
        """Reduce available copies by one when a book is borrowed."""
        if not self.is_available():
            raise ValueError(f"No available copies of '{self._title}' to borrow.")
        self._available_copies -= 1

    def return_copy(self) -> None:
        """Increase available copies by one when a book is returned."""
        if self._available_copies >= self._total_copies:
            raise ValueError("All copies are already marked as returned.")
        self._available_copies += 1

    # ---------- Serialization helpers (for persistence) ----------
    def to_dict(self) -> dict:
        return {
            "book_id": self._book_id,
            "title": self._title,
            "author": self._author,
            "total_copies": self._total_copies,
            "available_copies": self._available_copies,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Book":
        book = cls(data["book_id"], data["title"], data["author"], data["total_copies"])
        book._available_copies = data["available_copies"]
        return book

    def __repr__(self) -> str:
        return (f"Book(id={self._book_id!r}, title={self._title!r}, "
                f"author={self._author!r}, available={self._available_copies}/{self._total_copies})")
