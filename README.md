# img_web

Веб-приложение для загрузки изображений, получения ссылок на них и просмотра статистики просмотров. Проект состоит из Vue-интерфейса и трех backend-сервисов.

## Состав проекта

| Каталог | Назначение | Порт |
| --- | --- | --- |
| `frontend/` | Vue 3 + Vite: интерфейс приложения | Vite по умолчанию: `5173` |
| `main-service/` | Django REST Framework: регистрация, вход, JWT cookies, API изображений и статистики | `8000` |
| `image-service/` | FastAPI: загрузка, получение и удаление файлов в MinIO | `8080` |
| `click-service/` | FastAPI и Kafka consumer: запись событий просмотров и выдача статистики из ClickHouse | `8081`; Kafka: `9092` |

События просмотров передаются через Kafka и сохраняются в ClickHouse. Файлы хранятся в MinIO. Django API связывает frontend с сервисами хранения и аналитики.

## Запуск через Docker Compose

Compose-файлы находятся отдельно в каталогах сервисов. Перед запуском настройте `main-service/.env` со значениями для Django и PostgreSQL. Не публикуйте этот файл и не добавляйте секреты в Git.

Сервисы подключаются к общим внешним Docker-сетям. Перед запуском создайте сети, если их еще нет:

```bash
docker network create backend-network
docker network create backend-network-two
docker network create clickstack_internal
docker network create app_network
```

Затем запустите инфраструктуру и приложения из корня проекта:

```bash
docker compose -f main-service/docker-compose.yaml up --build -d
docker compose -f image-service/docker-compose.yaml up --build -d
docker compose -f click-service/docker-compose.yaml up --build -d
```

`click-service` ожидает ClickHouse с сетевым именем `clickhouse`; конфигурация ClickHouse не входит в эти Compose-файлы. Убедитесь, что ClickHouse доступен из Docker-сети `clickstack_internal`, а таблица `default.stats` создана с колонками `name_img`, `bucket_name` и `created_at`. Django также ожидает `.env` с настройками приложения и базы данных.

После запуска:

- Frontend в режиме разработки: из `frontend/` выполните `npm install`, затем `npm run dev`.
- Django API: `http://localhost:8000/api/`; административная панель: `http://localhost:8000/admin/`.
- FastAPI image service: `http://localhost:8080/docs`.
- FastAPI click service: `http://localhost:8081/docs`.
- MinIO API и консоль доступны на портах `9222` и `9223` соответственно.

Для локальной разработки frontend использует API по адресу `http://localhost:8000/api/` с передачей cookies. Проверьте настройки CORS и адрес API, если запускаете сервисы на других хостах или портах.

## Основные API-маршруты

Все маршруты Django API начинаются с `/api/`.

| Метод | Маршрут | Назначение |
| --- | --- | --- |
| `POST` | `/auth/registration/` | Регистрация пользователя |
| `POST` | `/auth/login/` | Вход и установка JWT cookies |
| `POST` | `/auth/logout/` | Выход |
| `POST` | `/token/refresh/` | Обновление access token |
| `GET` | `/image/get-all-image/` | Список изображений пользователя |
| `POST` | `/image/upload/` | Загрузка изображения (`multipart/form-data`, поле `image`) |
| `DELETE` | `/image/delete/?name=...` | Удаление изображения |
| `GET` | `/image/s/<key>` | Получение изображения пользователя |
| `GET` | `/image/stats/<key>` | Статистика отдельного изображения |
| `GET` | `/image/all-stats/<bucket>` | Общая статистика bucket |
| `GET` | `/g/?period=day&bucket_name=...` | Данные графика; периоды: `day`, `week`, `month`, `year` |

Загрузка, список, удаление и статистика требуют аутентификации. Публичная ссылка на файл имеет вид `/s/<bucket>/<key>`.

## Локальная разработка

Frontend:

```bash
cd frontend
npm install
npm run dev
```

Python-сервисы рассчитаны на Python `3.12` или новее; зависимости описаны в `pyproject.toml` каждого сервиса. Для полного локального запуска нужны PostgreSQL, MinIO, Kafka и ClickHouse с сетевыми адресами, соответствующими настройкам сервисов.
