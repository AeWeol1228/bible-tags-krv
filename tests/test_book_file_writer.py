import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import json
import tempfile
import pytest
from pathlib import Path
from book_file_writer import write

SAMPLE_BOOK = {
    "book": "창세기",
    "abbrev_ko": "창",
    "abbrev_en": "gn",
    "verses": [
        {"id": "gn_1_1", "ref": "창1:1", "content": "태초에 하나님이 천지를 창조하시니라", "tags": []},
    ]
}

def test_writes_to_correct_path():
    with tempfile.TemporaryDirectory() as tmp:
        result = write(SAMPLE_BOOK, tmp)
        assert result == Path(tmp) / "창세기.json"
        assert result.exists()

def test_file_content_matches_input():
    with tempfile.TemporaryDirectory() as tmp:
        result = write(SAMPLE_BOOK, tmp)
        with open(result, encoding="utf-8") as f:
            saved = json.load(f)
        assert saved == SAMPLE_BOOK

def test_creates_output_dir_if_missing():
    with tempfile.TemporaryDirectory() as tmp:
        nested = os.path.join(tmp, "new", "dir")
        result = write(SAMPLE_BOOK, nested)
        assert result.exists()

def test_idempotent_overwrite():
    with tempfile.TemporaryDirectory() as tmp:
        write(SAMPLE_BOOK, tmp)
        modified = {**SAMPLE_BOOK, "abbrev_ko": "변경"}
        write(modified, tmp)
        with open(Path(tmp) / "창세기.json", encoding="utf-8") as f:
            saved = json.load(f)
        assert saved["abbrev_ko"] == "변경"
