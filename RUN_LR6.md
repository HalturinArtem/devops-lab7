# ЛР №6. Работа с Docker

Выполнить команды из Ubuntu (WSL2). Docker Desktop должен быть запущен, WSL Integration включена для Ubuntu. Если используется Docker Engine в Ubuntu, проверьте его доступность командой `docker info`. Не устанавливайте оба варианта одновременно без необходимости.

## 1. Проверка среды

```bash
docker --version
docker compose version
docker info
sudo apt update && sudo apt install -y jq curl unzip
```

Распакуйте готовый архив и откройте папку `lab6`, например:

```bash
cd ~
unzip /mnt/c/Users/ВАШЕ_ИМЯ/Downloads/LR6_completed.zip
cd lab6
```

## 2. Отдельный контейнер nginx

```bash
N="$(whoami)-my-nginx"
docker pull nginx:alpine3.20
docker run -d --name "$N" -p 8000:80 nginx:alpine3.20
docker ps --filter "name=$N"
curl -I http://localhost:8000
```

Откройте http://localhost:8000 в браузере. Скриншот 1 — команда docker ps и приветственная страница.

```bash
docker logs "$N"
docker logs -f "$N"
```

Обновите страницу пару раз; завершите просмотр логов Ctrl+C (контейнер продолжит работу). Скриншот 2 — логи GET /.

```bash
docker inspect "$N" | jq -r '.[0].Created'
docker inspect "$N" | jq -r '.[0].Config.Env[] | select(startswith("NGINX_VERSION=")) | split("=")[1]'
docker inspect "$N" | jq -r '.[0].NetworkSettings.Networks[] | .IPAddress'
```

Скриншот 3 — дата создания, версия и IP. Версию также можно проверить командой `docker exec "$N" nginx -v`. Не копируйте чужие значения: IP и дата зависят от вашего запуска.

## 3. Python backend

```bash
cat backend/Dockerfile
docker build -t user-backend:lab6 ./backend
```

Скриншот 4 — результат сборки. Образ требует PostgreSQL; запуск в составе Compose предусмотрен ниже.

## 4. Java: обычная и multi-stage сборки

```bash
docker build -f java/plain.Dockerfile -t javaapp:huge ./java
docker build -f java/multi-stage.Dockerfile -t javaapp:slim ./java
docker images javaapp
```

Docker принимает только нижний регистр в имени репозитория образа, поэтому используется `javaapp`, а не `javaApp` из README. Если старый Maven-тег недоступен, повторите обе сборки с `--build-arg MAVEN_IMAGE=maven:3-eclipse-temurin-17` (одинаковый базовый образ для честного сравнения).

```bash
huge=$(docker image inspect javaapp:huge --format '{{.Size}}')
slim=$(docker image inspect javaapp:slim --format '{{.Size}}')
printf 'huge: %s bytes
slim: %s bytes
' "$huge" "$slim"
awk -v h="$huge" -v s="$slim" 'BEGIN {printf "Reduction: %.2f%%
", (h-s)/h*100}'
```

Скриншот 5 — docker images и сравнение. Проверка работы обоих образов (по очереди, чтобы не конфликтовать с API):

```bash
docker run -d --name lab6-java-huge -p 8081:8080 javaapp:huge
# После запуска Spring Boot:
curl http://localhost:8081/api/v1/system
docker stop lab6-java-huge
docker rm lab6-java-huge
docker run -d --name lab6-java-slim -p 8081:8080 javaapp:slim
# После запуска Spring Boot:
curl http://localhost:8081/api/v1/system
docker stop lab6-java-slim
docker rm lab6-java-slim
```

## 5. Docker Compose

Файл backend/.env уже создан из предоставленного примера; это учебный пароль, не используйте его в production. Если файл не сохранился после распаковки: `cp backend/.env.example backend/.env`.

```bash
docker compose config -q
docker compose up -d --build
docker compose ps
docker compose logs --tail=40
```

Если порт 80 занят, в docker-compose.yml у nginx замените `80:80` на `8082:80`, затем используйте http://localhost:8082. Откройте http://localhost в браузере. Скриншот 6 — все три сервиса в состоянии Up (api и db healthy). Скриншот 7 — фронтенд с созданным пользователем. Проверка API через nginx (если меняли порт, поменяйте адрес):

```bash
curl -i http://localhost/api/v1/users/
curl -i -X POST http://localhost/api/v1/users/ \
  -H 'Content-Type: application/json' \
  -d '{"name":"Artem","age":20,"male":true}'
curl http://localhost/api/v1/users/
```

Ожидается HTTP 200 для чтения и HTTP 201 для создания. Скриншот 8 — запросы и ответы. Для подтверждения сохранности данных остановите и снова запустите стек: `docker compose down`, `docker compose up -d`; запись должна сохраниться. Не используйте `down -v`, поскольку он удаляет том с БД.

## 6. Перед переходом к ЛР №7

Сохраните этот проект в своем GitHub-репозитории, предварительно исключив `.env`, `.venv`, кэши и Java target из Git. В ЛР №7 будем использовать именно этот backend и тесты ЛР №4. В архиве ЛР №6 папка backend/tests не содержала тестов, поэтому их нужно будет взять из ЛР №4 или написать новые с явным указанием.

## Изменения исходников

- Добавлены Python Dockerfile, два Java Dockerfile, docker-compose.yml, .dockerignore и учебный .env.
- В обработчиках SQLAlchemy `execute(...).first()/all()` заменены на `scalars(...).first()/all()`, чтобы получать объекты User, а не строки Row. Указан явный драйвер psycopg2.
- README backend перекодирован в UTF-8. В nginx явно добавлена runtime-библиотека zlib и убраны лишние права записи в /public. Оригинальные версии зависимостей и pdm.lock сохранены.
- Docker-демон отсутствовал в среде подготовки архива. Реальные контейнеры, размеры образов и скриншоты необходимо получить на компьютере с Docker.
