"""Тесты для парсера конфигурационного языка (вариант 12)."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
from parser import parse_file  # noqa: E402


@pytest.fixture
def write_tmp_file(tmp_path):
    """Фикстура для создания временного файла с конфигом."""
    def _write(content: str) -> Path:
        file = tmp_path / "test.cfg"
        file.write_text(content, encoding="utf-8")
        return file
    return _write


def test_numbers(write_tmp_file):
    """Тест парсинга чисел: целые, дробные, экспоненциальные."""
    content = (
        "table( "
        "int_val=> 42, "
        "float_val=> 3.14, "
        "dot_val=> .5, "
        "exp_val=> 1.2e3 "
        ")"
    )
    xml = parse_file(write_tmp_file(content))
    assert "42" in xml
    assert "3.14" in xml
    assert ".5" in xml
    assert "1.2e3" in xml


def test_strings(write_tmp_file):
    """Тест парсинга строк в одинарных кавычках."""
    content = "table( msg=> 'Hello World' )"
    xml = parse_file(write_tmp_file(content))
    assert "Hello World" in xml


def test_nested_dicts(write_tmp_file):
    """Тест вложенных словарей (table)."""
    content = """
    table(
        db=> table( host=> 'localhost', port=> 5432 ),
        app=> table( name=> 'my_app' )
    )
    """
    xml = parse_file(write_tmp_file(content))
    assert "<entry key='db'>" in xml
    assert "<entry key='host'>" in xml


def test_constants(write_tmp_file):
    """Тест объявления и использования констант (@{name})."""
    content = """
    max_conn= 100
    table( db=> table( max=> @{max_conn} ) )
    """
    xml = parse_file(write_tmp_file(content))
    assert "<const name='max_conn'>100</const>" in xml
    assert "<ref name='max_conn'/>" in xml


def test_comments(write_tmp_file):
    """Тест игнорирования однострочных комментариев (::)."""
    content = ":: Это комментарий\ntable( key=> 'value' )"
    xml = parse_file(write_tmp_file(content))
    assert "комментарий" not in xml
    assert "value" in xml