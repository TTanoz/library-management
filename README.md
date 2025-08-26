# Library Management System

A simple command-line library management system built with Python.  
Supports user management, book management, borrowing, returning, and generating overdue reports.  

---

## **Features**
- Add and select users
- Add books to the library
- List all books with availability status
- Search for books by title or author
- Borrow books with due dates
- Return books and update their status
- List a user's borrowed books
- Generate overdue reports

---

## **Project Structure**
```
library-management/
│
├── main.py                   # Main application file
├── data.json                 # Data file (auto-generated)
├── requirements.txt          # Project dependencies
├── README.md                 # Documentation
└── tests/                    # Test suite
    ├── conftest.py
    └── test_library_manager.py
```

---

## **Setup**

### 1. Clone the repository
```bash
git clone https://github.com/TTanoz/library-management
cd library-management
```

### 2. Create a virtual environment
```bash
python -m venv venv
```

### 3. Activate the virtual environment
- **Windows**:
```bash
venv\Scripts\activate
```
- **Mac/Linux**:
```bash
source venv/bin/activate
```

### 4. Install dependencies
```bash
pip install -r requirements.txt
```

---

## **Usage**
Run the CLI:
```bash
python main.py
```

---

## **Testing**
Run the full test suite:
```bash
pytest -v
```

---

## **License**
This project is licensed under the MIT License. You are free to use, modify, and distribute it.
