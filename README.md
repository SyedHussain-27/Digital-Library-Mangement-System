# 📚 Digital Library Management System

An OOP-based Digital Library Management System with a Streamlit GUI.

## Project Structure

```
digital_library/
├── book.py          # Book class (title, author, id, copies) — encapsulated fields
├── user.py          # User class (id, name, email, borrowed books)
├── library.py       # Library class — search, borrow, return, persistence, transaction log
├── app.py           # Streamlit GUI — menu-driven interface calling Library methods
├── requirements.txt
├── data/            # Auto-created; stores library_data.json (persisted state)
└── README.md
```

## OOP Concepts Demonstrated

- **Classes & Objects**: `Book`, `User`, `Library` are independent, well-defined classes.
- **Encapsulation**: All internal state (`_book_id`, `_available_copies`,
  `_borrowed_book_ids`, `_books`, `_users`, etc.) is private, accessed only through
  properties and methods — never modified directly from outside the class.
- **Single Responsibility**:
  - `Book` only knows about its own copies/availability.
  - `User` only knows about its own borrowed list.
  - `Library` orchestrates both and owns the borrow/return business rules
    (e.g. it won't let you borrow an unavailable book, or return a book
    you never borrowed).
- **Data hiding + validation**: setters are replaced by methods like
  `borrow_copy()`, `return_copy()`, `add_copies()` that validate input
  and raise `ValueError` on misuse.

## Features

| Feature                  | Where |
|---------------------------|-------|
| Add New Book               | `Library.add_book()` |
| Search Book by Title       | `Library.search_by_title()` |
| Search Book by Author      | `Library.search_by_author()` |
| Borrow Book                 | `Library.borrow_book()` |
| Return Book                 | `Library.return_book()` |
| View All Books              | `Library.all_books()` |
| Check Book Availability     | `Library.check_availability()` |
| User Management             | `Library.add_user()`, `Library.all_users()` |
| Borrow/Return Transaction Log | `Library.transaction_history()` |

The system ships with 5 sample books and 2 sample users pre-loaded the first
time you run it (see `Library.seed_sample_data()`), so the GUI isn't empty
on first launch.

## How to Run

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Launch the Streamlit app:
   ```bash
   streamlit run app.py
   ```

3. Your browser will open automatically (usually at `http://localhost:8501`).
   Use the sidebar menu to navigate between:
   - View All Books
   - Add New Book
   - Search by Title / Author
   - Check Availability
   - Borrow a Book
   - Return a Book
   - Manage Users
   - Transaction History

All data is saved to `data/library_data.json`, so your books, users, and
borrow records persist between sessions.

## Running Core Logic Without the GUI (optional, for testing)

```python
from library import Library

lib = Library("data/library_data.json")
lib.seed_sample_data()

book = lib.add_book("Deep Work", "Cal Newport", 2)
print(lib.search_by_title("deep"))

user = lib.add_user("Sara Ahmed")
lib.borrow_book(user.user_id, book.book_id)
print(lib.check_availability(book.book_id))
lib.return_book(user.user_id, book.book_id)
```

## Notes for Submission

- Take screenshots of each menu screen (View All Books, Add Book, Search,
  Borrow, Return, Availability check, Transaction History) while running
  `streamlit run app.py` to include in your submission.
- The `data/` folder will be created automatically on first run.
