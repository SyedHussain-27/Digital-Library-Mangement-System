"""
library.py
-----------
Defines the Library class: the central manager of the Digital Library
Management System. It owns all Book and User records, and exposes the
required operations (add book, search, borrow, return, availability
check) while keeping its internal data structures private
(ENCAPSULATION).

Also maintains a running transaction log ("borrowed book records")
of every borrow/return event, which the Streamlit UI can display.
"""

import json
import os
from datetime import datetime

from book import Book
from user import User


class Library:
    """Central OOP manager for books, users, and borrow/return transactions."""

    def __init__(self, data_file: str = None):
        self._books: dict[str, Book] = {}      # book_id -> Book
        self._users: dict[str, User] = {}      # user_id -> User
        self._transactions: list[dict] = []    # history log
        self._data_file = data_file

        if self._data_file and os.path.exists(self._data_file):
            self._load()

    # =========================================================
    # BOOK MANAGEMENT
    # =========================================================
    def add_book(self, title: str, author: str, total_copies: int, book_id: str = None) -> Book:
        """Add a new book. If book_id is not given, one is auto-generated.
        If a book with the same title & author already exists, its copy
        count is increased instead of creating a duplicate entry."""
        title = title.strip()
        author = author.strip()
        if not title or not author:
            raise ValueError("Title and Author cannot be empty.")
        if total_copies <= 0:
            raise ValueError("Total copies must be a positive number.")

        existing = self.search_by_title(title, exact=True)
        for b in existing:
            if b.author.lower() == author.lower():
                b.add_copies(total_copies)
                self._save()
                return b

        if not book_id:
            book_id = self._generate_book_id()
        if book_id in self._books:
            raise ValueError(f"Book ID '{book_id}' already exists.")

        book = Book(book_id, title, author, total_copies)
        self._books[book_id] = book
        self._save()
        return book

    def _generate_book_id(self) -> str:
        n = len(self._books) + 1
        candidate = f"B{n:04d}"
        while candidate in self._books:
            n += 1
            candidate = f"B{n:04d}"
        return candidate

    def all_books(self) -> list:
        return list(self._books.values())

    def get_book(self, book_id: str) -> Book:
        book = self._books.get(book_id)
        if not book:
            raise ValueError(f"No book found with ID '{book_id}'.")
        return book

    def search_by_title(self, keyword: str, exact: bool = False) -> list:
        keyword = keyword.strip().lower()
        if exact:
            return [b for b in self._books.values() if b.title.lower() == keyword]
        return [b for b in self._books.values() if keyword in b.title.lower()]

    def search_by_author(self, keyword: str) -> list:
        keyword = keyword.strip().lower()
        return [b for b in self._books.values() if keyword in b.author.lower()]

    def check_availability(self, book_id: str) -> bool:
        return self.get_book(book_id).is_available()

    # =========================================================
    # USER MANAGEMENT
    # =========================================================
    def add_user(self, name: str, email: str = "", user_id: str = None) -> User:
        name = name.strip()
        if not name:
            raise ValueError("User name cannot be empty.")
        if not user_id:
            user_id = self._generate_user_id()
        if user_id in self._users:
            raise ValueError(f"User ID '{user_id}' already exists.")
        user = User(user_id, name, email)
        self._users[user_id] = user
        self._save()
        return user

    def _generate_user_id(self) -> str:
        n = len(self._users) + 1
        candidate = f"U{n:04d}"
        while candidate in self._users:
            n += 1
            candidate = f"U{n:04d}"
        return candidate

    def all_users(self) -> list:
        return list(self._users.values())

    def get_user(self, user_id: str) -> User:
        user = self._users.get(user_id)
        if not user:
            raise ValueError(f"No user found with ID '{user_id}'.")
        return user

    # =========================================================
    # BORROW / RETURN
    # =========================================================
    def borrow_book(self, user_id: str, book_id: str) -> None:
        user = self.get_user(user_id)
        book = self.get_book(book_id)

        if not book.is_available():
            raise ValueError(f"'{book.title}' currently has no available copies.")

        book.borrow_copy()
        user.borrow_book(book_id)
        self._log_transaction("BORROW", user, book)
        self._save()

    def return_book(self, user_id: str, book_id: str) -> None:
        user = self.get_user(user_id)
        book = self.get_book(book_id)

        user.return_book(book_id)   # raises if not currently borrowed
        book.return_copy()
        self._log_transaction("RETURN", user, book)
        self._save()

    def _log_transaction(self, action: str, user: User, book: Book) -> None:
        self._transactions.append({
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "action": action,
            "user_id": user.user_id,
            "user_name": user.name,
            "book_id": book.book_id,
            "book_title": book.title,
        })

    def transaction_history(self) -> list:
        return list(reversed(self._transactions))

    def borrowed_books_for_user(self, user_id: str) -> list:
        user = self.get_user(user_id)
        return [self._books[bid] for bid in user.borrowed_book_ids if bid in self._books]

    def currently_borrowed_report(self) -> list:
        """Returns a flat list of {user, book} pairs for every book on loan."""
        report = []
        for user in self._users.values():
            for bid in user.borrowed_book_ids:
                if bid in self._books:
                    report.append({"user": user, "book": self._books[bid]})
        return report

    # =========================================================
    # PERSISTENCE (so the Streamlit app keeps data between runs)
    # =========================================================
    def _save(self) -> None:
        if not self._data_file:
            return
        payload = {
            "books": [b.to_dict() for b in self._books.values()],
            "users": [u.to_dict() for u in self._users.values()],
            "transactions": self._transactions,
        }
        os.makedirs(os.path.dirname(self._data_file), exist_ok=True)
        with open(self._data_file, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)

    def _load(self) -> None:
        with open(self._data_file, "r", encoding="utf-8") as f:
            payload = json.load(f)
        self._books = {b["book_id"]: Book.from_dict(b) for b in payload.get("books", [])}
        self._users = {u["user_id"]: User.from_dict(u) for u in payload.get("users", [])}
        self._transactions = payload.get("transactions", [])

    def seed_sample_data(self) -> None:
        """Populate with a few sample books/users if the library is empty."""
        if self._books or self._users:
            return
        self.add_book("The Hobbit", "J.R.R. Tolkien", 3)
        self.add_book("A Brief History of Time", "Stephen Hawking", 2)
        self.add_book("Clean Code", "Robert C. Martin", 4)
        self.add_book("Atomic Habits", "James Clear", 2)
        self.add_book("1984", "George Orwell", 3)
        self.add_user("Ayesha Khan", "ayesha@example.com")
        self.add_user("Bilal Ahmed", "bilal@example.com")
        self._save()
