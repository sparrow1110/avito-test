# PR Reviewer Assignment Service

Микросервис для автоматического назначения ревьюеров на Pull Request'ы.

## Функциональность

- Создание и управление командами и пользователями
- Автоматическое назначение ревьюеров при создании PR
- Переназначение ревьюеров
- Merge PR (идемпотентная операция)
- Получение списка PR для ревьювера
- Статистика по назначениям
- Покрытие интеграционными тестами

## Технологии

- **Backend**: FastAPI (Python)
- **Database**: PostgreSQL
- **ORM**: SQLAlchemy
- **Migrations**: Alembic
- **Docker + Docker Compose**

## Запуск

```bash
git clone https://github.com/sparrow1110/avito-test.git
cd avito-test

docker compose up --build    # полный запуск (сервис+тесты)
docker compose up --build app    # только сервис
docker compose run --rm tests    # тесты
```

Сервис будет доступен по адресу: http://localhost:8080

## API Endpoints

### Команды
- `POST /team/add` - Создать команду
- `GET /team/get` - Получить информацию о команде

### Пользователи
- `POST /users/setIsActive` - Установить статус активности пользователя
- `GET /users/getReview` - Получить PR пользователя как ревьювера

### Pull Requests
- `POST /pullRequest/create` - Создать PR
- `POST /pullRequest/merge` - Смержить PR
- `POST /pullRequest/reassign` - Переназначить ревьювера

### Дополнительные
- `GET /stats/assignments` - Статистика по назначениям
- `GET /health` - Health-check

