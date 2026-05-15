# «Серверная часть веб-приложения “Социальная сеть”»

## Технологии

- Backend: Python 3.12, FastAPI, SQLAlchemy, Alembic, JWT
- Databases: PostgreSQL, MongoDB, Redis
- Frontend: React + TypeScript
- Infrastructure: Docker, Docker Compose, Nginx

## MVC в проекте

- **Model**: `backend/app/models`, `backend/app/schemas`
- **View**: `frontend/src`
- **Controller**: `backend/app/routers`

## Возможности

- Регистрация, авторизация, `GET /auth/me`
- Профиль: просмотр и редактирование
- Посты: создание, список, один пост, посты пользователя, удаление
- Лайки: поставить/убрать, подсчет лайков
- Комментарии: добавить, список, удалить свой
- Подписки: подписаться/отписаться, списки followers/following
- Уведомления (MongoDB): лайк, комментарий, подписка
- Фото профиля и изображения постов хранятся в MongoDB
- Кеширование ленты в Redis (`GET /posts`)

## Запуск

1. Скопируйте переменные окружения:

```bash
cp .env.example .env
# или для Windows PowerShell:
copy .env.example .env
```

2. Запустите проект:

```bash
docker compose up --build
```

3. Откройте:

- Frontend: [http://localhost](http://localhost)
- Swagger: [http://localhost/api/docs](http://localhost/api/docs)

## Структура

```text
social-network/
  backend/
  frontend/
  nginx/
  docker-compose.yml
  .env.example
  README.md
```

## Минимальные API

- `POST /auth/register`
- `POST /auth/login`
- `GET /auth/me`
- `GET /users/{id}`
- `PUT /users/me`
- `POST /users/me/photo`
- `POST /posts`
- `GET /posts`
- `GET /posts/{id}`
- `GET /users/{id}/posts`
- `DELETE /posts/{id}`
- `POST /posts/{id}/like`
- `DELETE /posts/{id}/like`
- `POST /posts/{id}/comments`
- `GET /posts/{id}/comments`
- `DELETE /comments/{id}`
- `POST /users/{id}/follow`
- `DELETE /users/{id}/follow`
- `GET /users/{id}/followers`
- `GET /users/{id}/following`
- `GET /notifications`
- `GET /media/{id}`
