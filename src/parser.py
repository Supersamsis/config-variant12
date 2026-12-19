"""Парсер учебного конфигурационного языка (вариант 12).

Преобразует входной файл в XML. Использует Lark (Earley).
"""

import sys
from pathlib import Path

from lark import Lark, Transformer


GRAMMAR_FILE = Path(__file__).parent / "grammar.lark"
MIN_ARGS = 2


def load_grammar():
    """Загружает грамматику из файла grammar.lark."""
    return GRAMMAR_FILE.read_text(encoding="utf-8")


def create_parser():
    """Создаёт парсер на основе грамматики."""
    return Lark(load_grammar(), parser="earley")


class ConfigToXml(Transformer):
    """Трансформер дерева разбора в XML-строку."""

    def __init__(self):
        """Инициализирует хранилище вычисленных констант."""
        super().__init__()
        self.constants = {}

    def start(self, items):
        """Формирует корневой элемент XML."""
        parts = [i for i in items if isinstance(i, str) and i]
        header = "<?xml version='1.0' encoding='utf-8'?>\n<config>\n"
        return header + "".join(parts) + "</config>\n"

    def statement(self, items):
        """Обработка отдельного statement."""
        return items[0] if items else ""

    def const_def(self, items):
        """Объявление константы: имя= значение."""
        name = str(items[0])
        value = items[1]
        self.constants[name] = value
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
        """Значение: число, строка, словарь или ссылка."""
        return items[0] if items else ""

    def const_ref(self, items):
        """Вычисление ссылки @{имя} в значение константы."""
        name = str(items[0])
        return self.constants.get(name, f"<ref name='{name}'/>")

    def NUMBER(self, token):
        """Числовой литерал."""
        return str(token)

    def STRING(self, token):
        """Строковый литерал без кавычек."""
        return str(token)[1:-1]

    def NAME(self, token):
        """Имя идентификатора."""
        return str(token)

    def COMMENT(self, token):
        """Комментарий, в вывод не попадает."""
        return ""


def parse_file(filepath):
    """Парсит файл и возвращает XML-строку."""
    parser = create_parser()
    text = Path(filepath).read_text(encoding="utf-8")
    tree = parser.parse(text)
    return ConfigToXml().transform(tree)


def main():
    """Точка входа: файл из argv, XML в stdout."""
    if len(sys.argv) < MIN_ARGS:
        print("Usage: python parser.py <input_file>",
              file=sys.stderr)
        sys.exit(1)
    input_file = sys.argv[1]
    if not Path(input_file).exists():
        print(f"Error: file '{input_file}' not found",
              file=sys.stderr)
        sys.exit(1)
    try:
        print(parse_file(input_file), end="")
    except Exception as e:
        print(f"Parse error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()