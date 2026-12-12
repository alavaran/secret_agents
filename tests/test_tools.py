
import pytest

from tools import calculator, read_local_file, text_search


def test_calculator_success():
    result = calculator.invoke({"expression": "2 + 3 * 4"})
    assert result == "14"


def test_calculator_invalid_expression():
    with pytest.raises(Exception):
        calculator.invoke({"expression": "unknown_function(2)"})


def test_read_local_file_success():
    result = read_local_file.invoke({"filename": "example.txt"})
    assert "LangGraph" in result


def test_read_local_file_missing():
    with pytest.raises(FileNotFoundError):
        read_local_file.invoke({"filename": "missing_file.txt"})


def test_read_local_file_path_traversal():
    with pytest.raises(PermissionError):
        read_local_file.invoke({"filename": "../settings.py"})


def test_text_search_success():
    result = text_search.invoke({
        "query": "LangGraph",
        "text": "LangGraph is useful. LangGraph uses graphs."
    })
    assert "Found 2 matches" in result


def test_text_search_no_matches():
    result = text_search.invoke({
        "query": "Python",
        "text": "LangGraph is useful."
    })
    assert result == "No matches found"


def test_text_search_empty_query():
    with pytest.raises(ValueError):
        text_search.invoke({
            "query": "   ",
            "text": "Some text"
        })
