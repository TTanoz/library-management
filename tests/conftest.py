import sys
from pathlib import Path
import pytest
from unittest.mock import patch

# --- Make project root importable so we can `import main as app` ---
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))  # now importing from project root works

import main as app  # <-- main.py kökte

@pytest.fixture
def fresh_data():
    """Provide a clean library data object before each test."""
    return {"users": [], "books": [], "next_book_id": 1}

@pytest.fixture(autouse=True)
def isolate_storage(monkeypatch, tmp_path):
    """
    Keep tests from touching the real data.json.
    Redirect DATA_PATH to a temp file and stub out save_to_file.
    """
    tmp_data = tmp_path / "data.json"
    # app.DATA_PATH => tests sırasında tmp dosya
    monkeypatch.setattr(app, "DATA_PATH", tmp_data)
    # Dosyaya yazmayı tamamen etkisizleştir (istersen aşağıdaki satırı kaldırıp mock_save_to_file kullan)
    monkeypatch.setattr(app, "save_to_file", lambda data: None)

@pytest.fixture
def mock_save_to_file():
    """
    If you need to assert calls to save_to_file in a specific test,
    include this fixture param in that test.
    """
    with patch.object(app, "save_to_file") as mock_func:
        yield mock_func

@pytest.fixture
def capture_output(capsys):
    """Helper to capture stdout/stderr from functions that only print."""
    def _run(func, *args, **kwargs):
        func(*args, **kwargs)
        return capsys.readouterr()
    return _run