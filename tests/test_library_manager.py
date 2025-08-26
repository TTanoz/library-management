from pathlib import Path
import sys
sys.path.append(str(Path(__file__).resolve().parents[1]))
import json
from datetime import date
import builtins
import pytest

sys.path.insert(0, './src')
import main as app




def test_add_new_user(fresh_data):
    app.find_user_or_add(fresh_data, "Alice")
    assert fresh_data.get("users")[0].get("name") == "Alice"
    assert len(fresh_data.get("users")[0].get("borrowed")) == 0

def test_find_existing_user(fresh_data):
    fresh_data = {"users": [{"name": "Bob", "borrowed": []}]}
    app.find_user_or_add(fresh_data, "Bob")
    assert len(fresh_data.get("users")) == 1
    assert fresh_data.get("users")[0].get("name") == "Bob"

def test_empty_username(fresh_data):
    with pytest.raises(ValueError):
        app.find_user_or_add(fresh_data, " ")

def test_add_new_book(fresh_data):
    app.add_book(fresh_data, "Cain", "Jose Saramago")
    assert fresh_data.get("books")[0].get("title") == "Cain"
    assert fresh_data.get("books")[0].get("author") == "Jose Saramago"
    assert fresh_data.get("next_book_id") == 2

def test_add_new_book_with_empty_title_or_author(fresh_data):
        with pytest.raises(ValueError):
            app.add_book(fresh_data, "", "Author")
        with pytest.raises(ValueError):
            app.add_book(fresh_data, "Cain", "")

def test_list_books(fresh_data, capsys):
    app.add_book(fresh_data, "1984", "George Orwell")
    app.list_books(fresh_data)
    captured = capsys.readouterr()
    assert "1984" in captured.out
    assert "Available" in captured.out

def test_search_book_by_keyword(fresh_data, capsys):
    app.add_book(fresh_data, "Cain", "Jose Saramago")
    app.search_book(fresh_data, "Cain")
    captured = capsys.readouterr()
    assert "Cain" in captured.out
    assert "Jose" in captured.out
def test_search_book_by_ID(fresh_data, capsys):
    app.add_book(fresh_data, "Cain", "Jose Saramago")
    app.add_book(fresh_data, "1984", "George Orwell")
    book_id1 = app.search_book_with_book_id(fresh_data, 1)
    book_id2 = app.search_book_with_book_id(fresh_data, 2)
    assert book_id2.get("title") == "1984"
    assert book_id1.get("author") == "Jose Saramago"

def test_borrow_book(fresh_data, capsys):
    app.add_book(fresh_data, "Cain", "Jose Saramago")
    user = app.find_user_or_add(fresh_data, "TTanoz")
    app.borrow(fresh_data, user, 1, "2025-08-26")
    captured = capsys.readouterr()
    assert "borrowed to TTanoz" in captured.out

def test_borrow_a_book_with_invalid_date(fresh_data, capsys):
    app.add_book(fresh_data, "Cain", "Jose Saramago")
    user = app.find_user_or_add(fresh_data, "TTanoz")
    app.borrow(fresh_data, user, 1, "08-26-2025")
    captured = capsys.readouterr()
    assert "valid date" in captured.out

def test_return_a_book_state_changes(fresh_data, capsys):
    book = app.add_book(fresh_data, "Cain", "Jose Saramago")
    user = app.find_user_or_add(fresh_data, "TTanoz")
    app.borrow(fresh_data, user, book["id"], "2025-08-26")
    assert user["borrowed"] and user["borrowed"][0]["book_id"] == book["id"]
    assert user["borrowed"][0]["returned"] is False
    assert book["available"] is False
    app.return_book(fresh_data, user, book["id"])
    captured = capsys.readouterr()
    assert "Book returned" in captured.out
    assert user["borrowed"][0]["returned"] is True
    assert book["available"] is True

def test_list_user_borrows(fresh_data, capsys):
    book1 = app.add_book(fresh_data, "Cain", "Jose Saramago")
    book2 = app.add_book(fresh_data, "1984", "George Orwell")

    user1 = app.find_user_or_add(fresh_data, "TTanoz")
    user2 = app.find_user_or_add(fresh_data, "Frt")

    app.borrow(fresh_data, user1, book1["id"], "2025-08-26")
    app.borrow(fresh_data, user2, book2["id"], "2025-08-15")

    user1["borrowed"][0]["due"] = "2025-08-29"
    user1["borrowed"][0]["returned"] = False

    user2["borrowed"][0]["due"] = "2025-08-15"
    user2["borrowed"][0]["returned"] = True

    app.list_user_borrows(fresh_data, user1)
    captured1 = capsys.readouterr()
    assert "⏳ Soon (≤3 days)" in captured1.out

    app.list_user_borrows(fresh_data, user2)
    captured2 = capsys.readouterr()
    assert "✔ Returned" in captured2.out

def test_overdue_report(fresh_data, capsys):
    book1 = app.add_book(fresh_data, "Cain", "Jose Saramago")
    user1 = app.find_user_or_add(fresh_data, "TTanoz")
    app.borrow(fresh_data, user1, book1["id"], "2025-08-26")
    user1["borrowed"][0]["due"] = "2025-08-25"
    user1["borrowed"][0]["returned"] = False
    app.due_report(fresh_data)
    captured = capsys.readouterr()
    assert "Overdue" and "Cain" in captured.out

def test_verify_input_number_invalid_then_valid(monkeypatch):
    inputs = iter(["abc", "7"])
    monkeypatch.setattr(builtins, "input", lambda _: next(inputs))

    result = app.verify_input_number("Enter a number: ")
    assert result == 7

def test_verify_date_format(fresh_data):
    assert app.verify_date("26/08/2025") == False
    assert app.verify_date("2025-08-26") == True
