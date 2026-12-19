"""Парсер учебного конфигурационного языка (вариант 12).

Преобразует входной файл в XML-формат.
Использует библиотеку Lark для синтаксического разбора.
"""

import sys
from pathlib import Path

from lark import Lark, Transformer, Token, Tree


GRAMMAR_FILE = Path(__file__).parent / "grammar.lark"


def load_grammar():
    """Загружает грамматику из файла grammar.lark."""
    return GRAMMAR_FILE.read_text(encoding="utf-8")


def create_parser():
    """Создаёт парсер на основе грамматики."""
    grammar = load_grammar()
    return Lark(grammar, parser="earley")


class ConfigToXml(Transformer):
    """Трансформер: преобразует дерево разбора в XML-строку."""

    def start(self, items):
        """Корневой элемент XML."""
        parts = []
        for item in items:
            if isinstance(item, str) and item:
                parts.append(item)
        return "<?xml version='1.0' encoding='utf-8'?>\n<config>\n" + \
               "".join(parts) + "</config>\n"

    def statement(self, items):
        """Обработка отдельного statement."""
        if items:
            return items[0]
        return ""

    def const_def(self, items):
        """Объявление константы: имя= значение."""
        name = str(items[0])
        value = items[1]
        return f"  <const name='{name}'>{value}</const>\n"

    def dict_def(self, items):
        """Определение словаря: table(...)."""
        body = items[0] if items else ""
        return f"<table>{body}</table>"

    def dict_body(self, items):
        """Тело словаря: список записей."""
        return "".join(str(i) for i in items if i)

    def dict_entry(self, items):
        """Запись словаря: имя=> значение."""
        name = str(items[0])
        value = items[1]
        return f"<entry key='{name}'>{value}</entry>"

    def value(self, items):
        """Значение: число, строка, словарь или ссылка на константу."""
        if items:
            return items[0]
        return ""

    def const_ref(self, items):
        """Ссылка на константу: @{имя}."""
        name = str(items[0])
        return f"<ref name='{name}'/>"

    def NUMBER(self, token):
        """Числовой литерал."""
        return str(token)

    def STRING(self, token):
        """Строковый литерал (без кавычек)."""
        return str(token)[1:-1]

    def NAME(self, token):
        """Имя идентификатора."""
        return str(token)

    def COMMENT(self, token):
        """Комментарий (игнорируется в выводе)."""
        return ""


def parse_file(filepath):
    """Парсит файл и возвращает XML-строку."""
    parser = create_parser()
    text = Path(filepath).read_text(encoding="utf-8")
    tree = parser.parse(text)
    transformer = ConfigToXml()
    return transformer.transform(tree)


def main():
    """Точка входа: читает файл из аргумента, выводит XML в stdout."""
    if len(sys.argv) < 2:
        print("Usage: python parser.py <input_file>", file=sys.stderr)
        sys.exit(1)

    input_file = sys.argv[1]
    if not Path(input_file).exists():
        print(f"Error: file '{input_file}' not found", file=sys.stderr)
        sys.exit(1)

    try:
        xml_output = parse_file(input_file)
        print(xml_output, end="")
    except Exception as e:
        print(f"Parse error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()