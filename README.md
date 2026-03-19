# Library Management

Практическая работа по декларативному подходу в Python и Django.

## Использованные декларативные конструкции

### Models
- `ForeignKey`, `TextChoices`, `UniqueConstraint(condition=...)`
- параметры полей: `verbose_name`, `unique`, `db_index`
- кастомные `QuerySet` и менеджеры: `BookQuerySet`, `AuthorQuerySet`

### ORM-запросы
- `filter()`, `annotate()`, `aggregate()`
- `Count`, `Sum`
- `Q` для сложных условий
- `Case`, `When`, `Value` для вычисления статуса доступности
- `Exists`, `OuterRef` для декларативной проверки активных и просроченных выдач

### Функциональный подход
- чистая функция `calculate_reading_time()`
- `map()` + lambda
- list/dict comprehensions
- `functools.reduce()` в `get_report_data()`

### DRF
- `ModelSerializer`
- декларативная валидация в `validate()`
- поля связанных моделей через `source="book.title"` и `source="reader.name"`
- логика возврата книги через `update()`

## Запуск
```bash
python manage.py runserver
```
