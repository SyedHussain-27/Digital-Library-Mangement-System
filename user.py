"""
user.py
--------
Defines the User class for the Digital Library Management System.

Each user stores their own information and keeps track (via the
library's records) of which book IDs they currently have borrowed.
"""


class User:
    """Represents a library member/user."""

    def __init__(self, user_id: str, name: str, email: str = ""):
        self._user_id = user_id
        self._name = name
        self._email = email
        self._borrowed_book_ids = []  # list of book_id strings currently held

    # ---------- Properties ----------
    @property
    def user_id(self) -> str:
        return self._user_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def email(self) -> str:
        return self._email

    @property
    def borrowed_book_ids(self) -> list:
        # Return a copy so external code can't mutate internal state directly
        return list(self._borrowed_book_ids)

    # ---------- Behaviour ----------
    def borrow_book(self, book_id: str) -> None:
        if book_id in self._borrowed_book_ids:
            raise ValueError("User has already borrowed this book.")
        self._borrowed_book_ids.append(book_id)

    def return_book(self, book_id: str) -> None:
        if book_id not in self._borrowed_book_ids:
            raise ValueError("This book is not currently borrowed by the user.")
        self._borrowed_book_ids.remove(book_id)

    def has_borrowed(self, book_id: str) -> bool:
        return book_id in self._borrowed_book_ids

    # ---------- Serialization helpers ----------
    def to_dict(self) -> dict:
        return {
            "user_id": self._user_id,
            "name": self._name,
            "email": self._email,
            "borrowed_book_ids": list(self._borrowed_book_ids),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        user = cls(data["user_id"], data["name"], data.get("email", ""))
        user._borrowed_book_ids = list(data.get("borrowed_book_ids", []))
        return user

    def __repr__(self) -> str:
        return f"User(id={self._user_id!r}, name={self._name!r}, borrowed={self._borrowed_book_ids})"
