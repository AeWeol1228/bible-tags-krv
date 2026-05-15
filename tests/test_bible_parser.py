import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import pytest
from bible_parser import parse

GENESIS_RAW = [
    {
        "abbrev": "gn",
        "chapters": [
            ["태초에 하나님이 천지를 창조하시니라", "땅이 혼돈하고 공허하며"],
        ]
    }
]

def test_first_verse_id_and_ref():
    books = parse(GENESIS_RAW)
    first_verse = books[0]["verses"][0]
    assert first_verse["id"] == "gn_1_1"
    assert first_verse["ref"] == "창1:1"

def test_book_metadata_mapping():
    books = parse(GENESIS_RAW)
    book = books[0]
    assert book["book"] == "창세기"
    assert book["abbrev_ko"] == "창"
    assert book["abbrev_en"] == "gn"

def test_all_verses_have_empty_tags():
    books = parse(GENESIS_RAW)
    for verse in books[0]["verses"]:
        assert verse["tags"] == []

def test_no_verses_lost():
    raw = [
        {
            "abbrev": "gn",
            "chapters": [
                ["절1", "절2", "절3"],
                ["절4", "절5"],
            ]
        }
    ]
    books = parse(raw)
    assert len(books[0]["verses"]) == 5
