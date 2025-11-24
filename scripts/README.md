# Scripts Directory

Полезные скрипты для разработки и управления Mini CRM Backend.

## Доступные скрипты

### 🚀 start.sh
Запускает приложение в Docker контейнерах.

```bash
./scripts/start.sh
```

**Что делает:**
- Проверяет наличие `.env` файла (создает из `.env.example` если нужно)
- Запускает Docker Compose
- Ждет готовности базы данных
- Проверяет health endpoint
- Показывает доступные URLs

### 🧪 test.sh
Запускает все тесты с coverage репортом.

```bash
./scripts/test.sh
```

**Что делает:**
- Проверяет что контейнеры запущены
- Запускает pytest с coverage
- Показывает детальный отчет о покрытии кода

### 🔍 lint.sh
Проверяет качество кода.

```bash
./scripts/lint.sh
```

**Что делает:**
- Запускает Ruff (code style)
- Запускает Mypy (type checking)

### 🗄️ migrate.sh
Управляет миграциями базы данных.

```bash
# Применить все миграции
./scripts/migrate.sh upgrade

# Откатить последнюю миграцию
./scripts/migrate.sh downgrade

# Создать новую миграцию
./scripts/migrate.sh create "Add new field"

# Показать историю миграций
./scripts/migrate.sh history

# Показать текущую версию БД
./scripts/migrate.sh current
```

### 🧹 clean.sh
Очищает временные файлы проекта.

```bash
./scripts/clean.sh
```

**Что делает:**
- Останавливает Docker контейнеры
- Удаляет Python cache (`__pycache__`, `.pyc`)
- Удаляет pytest и mypy cache
- Удаляет coverage файлы

## Сделать скрипты исполняемыми

```bash
chmod +x scripts/*.sh
```

## Использование в CI/CD

Эти скрипты можно использовать в CI/CD пайплайнах:

```yaml
# .gitlab-ci.yml example
test:
  script:
    - ./scripts/test.sh

lint:
  script:
    - ./scripts/lint.sh
```

