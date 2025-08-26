import json
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime, date

# -------- Settings --------
DATA_PATH = Path("data.json")
DATE_TYPE = "%Y-%m-%d"


# -------- Storage --------
def load_from_file() -> Dict[str, Any]:
    """Load library data from JSON file, return a safe default if missing/invalid."""
    default_data = {"users": [], "books": [], "next_book_id": 1}
    if not DATA_PATH.exists():
        return default_data
    try:
        content = DATA_PATH.read_text(encoding="utf-8").strip()
        if not content:
            return default_data
        data = json.loads(content)

        # schema guards
        if "users" not in data or not isinstance(data["users"], list):
            data["users"] = []
        if "books" not in data or not isinstance(data["books"], list):
            data["books"] = []
        if "next_book_id" not in data or not isinstance(data["next_book_id"], int):
            data["next_book_id"] = 1

        return data
    except (json.JSONDecodeError, OSError):
        return default_data


def save_to_file(data: Dict[str, Any]) -> None:
    """Persist full data back to JSON."""
    DATA_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=4), encoding="utf-8")


# -------- Helpers --------
def verify_input_number(text: str) -> int:
    """Loop until user enters a valid integer."""
    while True:
        choice = input(text).strip()
        if not choice:
            print("Please enter a value.")
            continue
        try:
            return int(choice)
        except ValueError:
            print("Please give a valid number.")


def verify_date(date_string: Optional[str]) -> bool:
    """Return True if date_string matches DATE_TYPE format."""
    try:
        datetime.strptime(date_string, DATE_TYPE)
        return True
    except (TypeError, ValueError):
        return False


# -------- Users --------
def find_user_or_add(data: Dict[str, Any], username: str) -> Dict[str, Any]:
    """Find existing user by name; if not found, create and persist."""
    trimmed_username = username.strip()
    if not trimmed_username:
        raise ValueError("User name cannot be empty.")

    for user in data.get("users", []):
        if user.get("name") == trimmed_username:
            return user

    new_user = {"name": trimmed_username, "borrowed": []}
    data.setdefault("users", []).append(new_user)
    save_to_file(data)
    return new_user


# -------- Books --------
def add_book(data: Dict[str, Any], title: str, author: str) -> Dict[str, Any]:
    title = (title or "").strip()
    author = (author or "").strip()

    if not title or not author:
        raise ValueError("Book title and author cannot be empty.")

    if "books" not in data or not isinstance(data["books"], list):
        data["books"] = []
    if "next_book_id" not in data or not isinstance(data["next_book_id"], int):
        data["next_book_id"] = 1

    book_id = data["next_book_id"]
    book = {"id": book_id, "title": title, "author": author, "available": True}

    data["books"].append(book)
    data["next_book_id"] = book_id + 1

    save_to_file(data)
    print("Book added to library.")
    return book


def list_books(data: Dict[str, Any]) -> None:
    books = data.get("books", [])
    if not books:
        print("No books in library.")
        return

    for book in books:
        status = "Available" if book.get("available", False) else "Not Available"
        print(f"{book['id']}. {book['title']} ({book['author']}) - {status}")


def search_book(data: Dict[str, Any], key: str) -> None:
    key = (key or "").strip().lower()
    books = data.get("books", [])
    results = [
        b for b in books
        if key and (key in b["title"].lower() or key in b["author"].lower())
    ]
    if not results:
        print("No match.")
    else:
        for b in results:
            print(f"{b['id']} - {b['title']} ({b['author']})")


def search_book_with_book_id(data: Dict[str, Any], book_id: int) -> Optional[Dict[str, Any]]:
    for book in data.get("books", []):
        if book.get("id") == book_id:
            return book
    return None


# -------- Borrow / Return --------
def borrow(data: Dict[str, Any], user: Dict[str, Any], book_id: int, due_str: str) -> None:
    """Borrow a book for the user with a due date."""
    book = search_book_with_book_id(data, book_id)
    if book is None:
        print("No book found with that ID.")
        return

    if not book.get("available", False):
        print(f"Book {book_id} is already borrowed.")
        return

    if not verify_date(due_str):
        print("Please provide a valid date (YYYY-MM-DD).")
        return

    record = {"book_id": book_id, "due": due_str, "returned": False}
    user.setdefault("borrowed", []).append(record)
    book["available"] = False
    save_to_file(data)
    print(f"Book {book_id} borrowed to {user.get('name', 'Unknown')}.")


def return_book(data: Dict[str, Any], user: Dict[str, Any], book_id: int) -> None:
    """Return a previously borrowed book for the user."""
    record = None
    for r in user.get("borrowed", []):
        if r.get("book_id") == book_id and not r.get("returned", False):
            record = r
            break

    if record is None:
        print("This user has no active loan for this book.")
        return

    record["returned"] = True
    book = search_book_with_book_id(data, book_id)
    if book is not None:
        book["available"] = True
    save_to_file(data)
    print("Book returned.")


def list_user_borrows(data: Dict[str, Any], user: Dict[str, Any]) -> None:
    """List all borrowed books for a user with status."""
    borrows = user.get("borrowed", [])
    if not borrows:
        print("No borrowed books.")
        return

    today = date.today()
    for rec in borrows:
        book = search_book_with_book_id(data, rec.get("book_id"))
        title = book["title"] if book else f"(id={rec.get('book_id')})"

        try:
            due = datetime.strptime(rec.get("due", ""), DATE_TYPE).date()
        except (TypeError, ValueError):
            status = "❓ Invalid date"
            due_str = rec.get("due", "N/A")
        else:
            if rec.get("returned", False):
                status = "✔ Returned"
            elif due < today:
                status = "⚠ Overdue"
            elif (due - today).days <= 3:
                status = "⏳ Soon (≤3 days)"
            else:
                status = "On time"
            due_str = due.isoformat()

        print(f"- {title} - {due_str} [{status}]")


def due_report(data: Dict[str, Any]) -> None:
    """Print a report of all overdue (unreturned & past due) borrows across users."""
    today = date.today()
    due_list = []

    for user in data.get("users", []):
        for record in user.get("borrowed", []):
            if record.get("returned", False):
                continue
            try:
                due_date = datetime.strptime(record.get("due", ""), DATE_TYPE).date()
            except (TypeError, ValueError):
                continue
            if due_date < today:
                due_list.append({
                    "user": user.get("name", "Unknown"),
                    "book_id": record.get("book_id"),
                    "due": due_date
                })

    if not due_list:
        print("No overdue books.")
    else:
        print("Overdue Books:")
        for item in due_list:
            book = search_book_with_book_id(data, item["book_id"])
            title = book["title"] if book else f"(ID {item['book_id']})"
            print(f"- {item['user']} → {title} (Due: {item['due']})")


# -------- CLI --------
def main() -> None:
    data = load_from_file()
    active_user = None

    while True:
        print("\nLibrary Menu:")
        print("1. Select or Add User")
        print("2. Add Book")
        print("3. List All Books")
        print("4. Search Book")
        print("5. Borrow Book")
        print("6. Return Book")
        print("7. List User's Borrowed Books")
        print("8. Overdue Report")
        print("9. Exit")

        choice = verify_input_number("Your choice: ")

        if choice == 1:
            name = input("Enter user name: ")
            active_user = find_user_or_add(data, name)

        elif choice == 2:
            title = input("Enter book title: ")
            author = input("Enter author name: ")
            add_book(data, title, author)

        elif choice == 3:
            list_books(data)

        elif choice == 4:
            keyword = input("Enter search keyword: ")
            search_book(data, keyword)

        elif choice == 5:
            if active_user is None:
                print("Please select a user first.")
                continue
            book_id = verify_input_number("Enter book ID to borrow: ")
            due = input(f"Enter due date ({DATE_TYPE}): ")
            borrow(data, active_user, book_id, due)

        elif choice == 6:
            if active_user is None:
                print("Please select a user first.")
                continue
            book_id = verify_input_number("Enter book ID to return: ")
            return_book(data, active_user, book_id)

        elif choice == 7:
            if active_user is None:
                print("Please select a user first.")
                continue
            list_user_borrows(data, active_user)

        elif choice == 8:
            due_report(data)

        elif choice == 9:
            print("Goodbye!")
            break

        else:
            print("Invalid choice, please try again.")


if __name__ == "__main__":
    main()
