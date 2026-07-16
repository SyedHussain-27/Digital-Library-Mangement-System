"""
app.py
-------
Streamlit GUI for the Digital Library Management System.

This file contains NO business logic itself — it only calls methods
on the Library object (library.py), which in turn uses Book (book.py)
and User (user.py). This keeps OOP concerns cleanly separated from
the presentation layer.

Run with:
    streamlit run app.py
"""

import streamlit as st
import pandas as pd

from library import Library

DATA_FILE = "data/library_data.json"

st.set_page_config(page_title="Digital Library Management System", page_icon="📚", layout="wide")


# ---------------------------------------------------------------
# Initialize the Library object once per session (persisted to disk)
# ---------------------------------------------------------------
@st.cache_resource
def get_library() -> Library:
    lib = Library(DATA_FILE)
    lib.seed_sample_data()
    return lib


library = get_library()


def books_to_df(books) -> pd.DataFrame:
    if not books:
        return pd.DataFrame(columns=["Book ID", "Title", "Author", "Available", "Total"])
    return pd.DataFrame([{
        "Book ID": b.book_id,
        "Title": b.title,
        "Author": b.author,
        "Available": b.available_copies,
        "Total": b.total_copies,
        "Status": "✅ Available" if b.is_available() else "❌ Not Available",
    } for b in books])


# ---------------------------------------------------------------
# Sidebar navigation
# ---------------------------------------------------------------
st.sidebar.title("📚 Digital Library")
menu = st.sidebar.radio(
    "Menu",
    [
        "View All Books",
        "Add New Book",
        "Search by Title",
        "Search by Author",
        "Check Availability",
        "Borrow a Book",
        "Return a Book",
        "Manage Users",
        "Transaction History",
    ],
)

st.sidebar.markdown("---")
st.sidebar.caption(f"📖 Total titles: {len(library.all_books())}")
st.sidebar.caption(f"👥 Total users: {len(library.all_users())}")

st.title("Digital Library Management System")

# =================================================================
# VIEW ALL BOOKS
# =================================================================
if menu == "View All Books":
    st.subheader("📋 All Books in the Library")
    df = books_to_df(library.all_books())
    st.dataframe(df, use_container_width=True, hide_index=True)

# =================================================================
# ADD NEW BOOK
# =================================================================
elif menu == "Add New Book":
    st.subheader("➕ Add a New Book")
    with st.form("add_book_form", clear_on_submit=True):
        title = st.text_input("Title")
        author = st.text_input("Author")
        copies = st.number_input("Total Copies", min_value=1, value=1, step=1)
        submitted = st.form_submit_button("Add Book")

    if submitted:
        try:
            book = library.add_book(title, author, int(copies))
            st.success(f"✅ '{book.title}' by {book.author} added/updated (ID: {book.book_id}).")
        except ValueError as e:
            st.error(f"❌ {e}")

# =================================================================
# SEARCH BY TITLE
# =================================================================
elif menu == "Search by Title":
    st.subheader("🔍 Search Book by Title")
    keyword = st.text_input("Enter a title or keyword")
    if keyword:
        results = library.search_by_title(keyword)
        if results:
            st.dataframe(books_to_df(results), use_container_width=True, hide_index=True)
        else:
            st.warning("No books matched that title.")

# =================================================================
# SEARCH BY AUTHOR
# =================================================================
elif menu == "Search by Author":
    st.subheader("🔍 Search Book by Author")
    keyword = st.text_input("Enter an author name or keyword")
    if keyword:
        results = library.search_by_author(keyword)
        if results:
            st.dataframe(books_to_df(results), use_container_width=True, hide_index=True)
        else:
            st.warning("No books matched that author.")

# =================================================================
# CHECK AVAILABILITY
# =================================================================
elif menu == "Check Availability":
    st.subheader("📗 Check Book Availability")
    books = library.all_books()
    if not books:
        st.info("No books in the library yet.")
    else:
        options = {f"{b.title} — {b.author} ({b.book_id})": b.book_id for b in books}
        choice = st.selectbox("Select a book", list(options.keys()))
        if st.button("Check Availability"):
            book_id = options[choice]
            book = library.get_book(book_id)
            if book.is_available():
                st.success(f"✅ '{book.title}' is available ({book.available_copies}/{book.total_copies} copies).")
            else:
                st.error(f"❌ '{book.title}' is currently not available (0/{book.total_copies} copies).")

# =================================================================
# BORROW A BOOK
# =================================================================
elif menu == "Borrow a Book":
    st.subheader("📕 Borrow a Book")
    users = library.all_users()
    books = library.all_books()

    if not users:
        st.info("Add a user first from 'Manage Users'.")
    elif not books:
        st.info("No books in the library yet.")
    else:
        user_options = {f"{u.name} ({u.user_id})": u.user_id for u in users}
        book_options = {f"{b.title} — {b.author} ({b.book_id}) [{b.available_copies} left]": b.book_id for b in books}

        user_choice = st.selectbox("Select User", list(user_options.keys()))
        book_choice = st.selectbox("Select Book", list(book_options.keys()))

        if st.button("Borrow Book"):
            try:
                library.borrow_book(user_options[user_choice], book_options[book_choice])
                st.success("✅ Book borrowed successfully!")
                st.rerun()
            except ValueError as e:
                st.error(f"❌ {e}")

# =================================================================
# RETURN A BOOK
# =================================================================
elif menu == "Return a Book":
    st.subheader("📘 Return a Book")
    users = library.all_users()

    if not users:
        st.info("No users found.")
    else:
        user_options = {f"{u.name} ({u.user_id})": u.user_id for u in users}
        user_choice = st.selectbox("Select User", list(user_options.keys()))
        user_id = user_options[user_choice]

        borrowed = library.borrowed_books_for_user(user_id)
        if not borrowed:
            st.info("This user has no borrowed books.")
        else:
            book_options = {f"{b.title} ({b.book_id})": b.book_id for b in borrowed}
            book_choice = st.selectbox("Select Book to Return", list(book_options.keys()))

            if st.button("Return Book"):
                try:
                    library.return_book(user_id, book_options[book_choice])
                    st.success("✅ Book returned successfully!")
                    st.rerun()
                except ValueError as e:
                    st.error(f"❌ {e}")

# =================================================================
# MANAGE USERS
# =================================================================
elif menu == "Manage Users":
    st.subheader("👥 Manage Users")

    with st.form("add_user_form", clear_on_submit=True):
        name = st.text_input("Full Name")
        email = st.text_input("Email (optional)")
        add_user_submitted = st.form_submit_button("Add User")

    if add_user_submitted:
        try:
            user = library.add_user(name, email)
            st.success(f"✅ User '{user.name}' added (ID: {user.user_id}).")
        except ValueError as e:
            st.error(f"❌ {e}")

    st.markdown("---")
    st.write("**All Users**")
    users = library.all_users()
    if users:
        df = pd.DataFrame([{
            "User ID": u.user_id,
            "Name": u.name,
            "Email": u.email,
            "Books Currently Borrowed": len(u.borrowed_book_ids),
        } for u in users])
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("No users yet.")

# =================================================================
# TRANSACTION HISTORY
# =================================================================
elif menu == "Transaction History":
    st.subheader("🧾 Borrow / Return Records")
    history = library.transaction_history()
    if history:
        st.dataframe(pd.DataFrame(history), use_container_width=True, hide_index=True)
    else:
        st.info("No transactions yet.")

    st.markdown("---")
    st.write("**Currently Borrowed Books (Live Records)**")
    report = library.currently_borrowed_report()
    if report:
        df = pd.DataFrame([{
            "User": r["user"].name,
            "User ID": r["user"].user_id,
            "Book": r["book"].title,
            "Book ID": r["book"].book_id,
        } for r in report])
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("No books are currently on loan.")
