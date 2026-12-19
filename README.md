# Парсер учебного конфигурационного языка (Вариант 12)

## 1. Общее описание
Инструмент командной строки для разбора учебного
конфигурационного языка (вариант 12) и преобразования
его в формат XML. Синтаксический разбор выполняется
специализированным инструментом Lark (алгоритм Earley).
Синтаксические ошибки выявляются с выдачей сообщений
в стандартный поток ошибок (stderr).

## 2. Описание функций и настроек
- Вход: путь к файлу конфигурации — единственный
  аргумент командной строки.
- Выход: XML-текст в стандартный вывод (stdout).
- Код возврата: 0 при успехе, 1 при ошибке.
- Синтаксис языка:
  - комментарии `:: ...` (однострочные);
  - числа `-?(\d+|\d+\.\d*|\.\d+)([eE][-+]?\d+)?`;
  - строки `'...'`;
  - словари `table( имя=> значение, ... )`;
  - имена `[_a-zA-Z]+`;
  - константы: объявление `имя= значение`,
    вычисление `@{имя}` (подставляется значение).

## 3. Сборка и запуск тестов
Установка зависимостей:
```bash
pip install -r requirements.txt
```
Запуск тестов:
```bash
pytest tests/ -v
```

## 4. Примеры использования
Запуск (Windows):
```bat
.\run.bat examples\database.cfg
```
Запуск (Linux/macOS):
```bash
./run.sh examples/database.cfg
```
Пример вывода для examples/database.cfg.
Для читаемости показан с переносами; реально
парсер печатает XML одной строкой:
```xml
<?xml version='1.0' encoding='utf-8'?>
<config>
  <const name='db_host'>localhost</const>
  <const name='db_port'>5432</const>
  <const name='database'>
    <table>
      <entry key='host'>localhost</entry>
      <entry key='port'>5432</entry>
      <entry key='credentials'>
        <table>
          <entry key='user'>admin</entry>
          <entry key='password'>secret123</entry>
        </table>
      </entry>
    </table>
  </const>
</config>
```
В репозитории 3 примера из разных предметных
областей: examples/database.cfg (база данных),
examples/web_server.cfg (веб-сервер),
examples/game_settings.cfg (настройки игры).