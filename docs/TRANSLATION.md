# RU→EN translation glossary and conventions

This document is the **single source of truth** for translating the dbPager
documentation from Russian to English. It exists so that the same Russian term
always becomes the same English term across all pages, and so that code and
identifiers are never accidentally translated.

The site is **English-only** (the Russian source is dropped per the migration
plan). The Russian Markdown under `docs/` is the source material; the English
output replaces it.

---

## 1. Core domain terminology

Frequency-ranked from the actual Russian source. Use the English term on the
right **everywhere**, in all inflected forms as appropriate.

| Russian | English | Notes |
|---|---|---|
| тег | tag | `dbp:var`, `dbp:sql`, etc. — never translate the tag names themselves |
| документ | document | |
| переменная | variable | |
| предопределённая переменная | predefined variable | |
| глобальная переменная | global variable | |
| параметр | parameter | |
| обязательный параметр | required parameter | |
| необязательный параметр | optional parameter | |
| значение | value | |
| имя | name | |
| язык | language | |
| функция | function | |
| выражение | expression | |
| операнд | operand | |
| оператор | operator | |
| результат | result | |
| запрос | query | |
| хранилище данных | data storage | `dbp:bdb` storage |
| файл | file | |
| каталог | directory | |
| сервер | server | dbPager Server |
| модуль | module | |
| расширение | extension | |
| страница | page | |
| исключение | exception | |
| ошибка | error | |
| пространство имён | namespace | |
| обработка исключений | exception handling | |
| конфигурация | configuration | |
| таблица | table | |
| поле | field | |
| транзакция | transaction | |
| цикл | loop | |
| итерация | iteration | |
| выборка | selection / query result | "выборка данных" = data query/selection |
| подпрограмма | subroutine | |
| генерация | generation | |
| разметка | markup | |
| контекст | context | |
| соединение | connection | DB connection |
| библиотека | library | |
| инструкция | statement | |
| шаблон | template | |

## 2. Section / navigation names

Fixed English names used in `mkdocs.yml` nav and page titles:

| Russian section | English nav name |
|---|---|
| О проекте / Об авторе | About |
| Руководство пользователя языка | Language Guide |
| Руководство программиста | Programmer's Guide |
| Библиотека | Library |
| Модули | Modules |
| Руководство системного администратора | System Administrator's Guide |
| Заметки о выпуске | Release Notes |

Page-level:
- Обзор языка → Language overview
- Переменные и выражения → Variables and expressions
- Ветвление и циклы → Control flow
- Подпрограммы → Subroutines
- Обработка исключений → Exception handling
- Строковые операции → String operations
- XML и данные → XML and data
- Системные вызовы → System calls
- Индекс → Index
- Краткое содержание → Summary

## 3. Hard rules — do NOT translate

These must pass through **verbatim**. The translation pass skips them and CI
verifies code fences are byte-identical between RU and EN.

1. **All fenced code blocks** (```` ``` ````) — XML samples, config snippets,
   shell commands, program listings.
2. **All inline code spans** (`` `dbp:var` ``, `` `name=` ``, `` `<tag>` ``).
3. **Tag/attribute/element names**: `dbp:var`, `dbp:sql`, `name`, `value`,
   `href`, `storage`, `bdb:`, `odbc:`, `mod_dbp`, `dbp_pgsql`, etc.
4. **File paths and identifiers**: `httpd.conf`, `dbpager.conf`, `/etc/`, etc.
5. **Anchor IDs** (`{#var_types}`, `{#expressions}`) — kept stable across
   languages so cross-links keep resolving.
6. **Product names**: dbPager, dbPager Server, Apache, PostgreSQL, MySQL,
   SQLite, Berkeley DB, LDAP, OpenSSL, libpqxx, PCRE2.

## 4. Style conventions

- **Register:** modern technical documentation. The Russian source uses 2008-era
  formal "Вы"/"В этом разделе Вы найдете" — render it as neutral present-tense
  technical prose ("This section describes…", "The tag does…"), not literal
  "you will find here".
- **Voice:** prefer active voice; address the reader as "you" only where the
  original does.
- **Sentence length:** split run-on Russian sentences into shorter English ones
  where it aids clarity.
- **Headings:** sentence case ("Variables and expressions", not "Variables And
  Expressions"), matching the existing English seed pages.
- **Admonitions:** keep the type (`!!! note`, `!!! tip`, `!!! caution`,
  `!!! example`); translate only the title and body.

## 5. Verification gates (run before marking translation complete)

1. `mkdocs build --strict` — zero errors/warnings.
2. **Code-fence integrity:** every fenced block in the EN page must be
   byte-identical to the corresponding RU block. Enforced by
   `tools/check-translation.py`.
3. **Link/anchor check:** 0 broken links, 0 broken anchors.
4. **Glossary consistency:** no page uses a variant not listed in §1.
