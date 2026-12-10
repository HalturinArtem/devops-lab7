# ЛР №7. GitHub Actions для проекта ЛР №6

Распаковать этот архив в корень существующего `~/lab6/lab6` (не создавать новый backend).
Тесты написаны для существующих API, поскольку исходники ЛР №4 не предоставлены.
Тесты используют временную SQLite, не затрагивая рабочую PostgreSQL.

## Локальная проверка (WSL)

```bash
cd ~/lab6/lab6
docker run --rm --entrypoint sh \
  -v "$PWD/backend/tests:/app/tests:ro" \
  user-backend:lab6 -c '/app/.venv/bin/python -m ensurepip --upgrade && /app/.venv/bin/python -m pip install pytest httpx && /app/.venv/bin/python -m pytest -v /app/tests'
```

Ожидается 7 passed. Сохранить скриншот.

## GitHub

Создать новый пустой репозиторий (без README, .gitignore и LICENSE). Для GitHub Free можно выбрать Public, если разрешено публиковать учебный код; защита веток в приватных репозиториях может требовать платного плана. Не публиковать пароли и токены.

```bash
git status
git init -b main   # только если репозиторий еще не создан
git add .
git add -f docker-compose.yml  # исходный .gitignore исключает этот файл
git diff --cached --stat
git ls-files backend/.env  # вывод должен быть пустым
git commit -m "Lab 7: CI/CD workflows and tests"
git branch dev
git remote add origin https://github.com/USERNAME/REPOSITORY.git
# Если origin уже есть, сначала проверить git remote -v и выбрать правильный репозиторий.
```

## Docker Hub

Создать репозиторий `my-app` и personal access token с правами Read & Write.
GitHub: Settings → Secrets and variables → Actions. Variables: `DOCKERHUB_USERNAME`;
Secrets: `DOCKERHUB_TOKEN`. Использовать токен, не пароль. Не присылать токен в чат.
После настройки выполнить `git push -u origin main` и проверить Full tests, Build and Delivery.
На Docker Hub должен появиться `my-app:latest`.

## Регрессия и защита ветки

Сначала открыть пробный PR с безвредным изменением, чтобы GitHub зарегистрировал проверку
Regression test. Затем Settings → Branches → Add branch protection rule → main →
Require a pull request before merging, Require status checks to pass before merging,
выбрать Regression test (имя job). Запретить обход правила администратором, если доступно.
Закрыть пробный PR либо слить его после прохождения тестов. Если слили, синхронизировать dev с main.

В dev изменить строку `user.age = data.age` в `create_user` на `user.age = data.age + 1`
(только первое вхождение в backend/src/user_backend/routers/user.py). Commit, push, открыть PR dev → main.
Скриншот красной Regression test и заблокированной кнопки Merge. Закрыть PR без слияния.
Восстановить строку `user.age = data.age` и добавить безвредное изменение (например, комментарий к функции).
Commit, push, открыть PR заново. Скриншот зеленой Regression test и разрешенного слияния.
После слияния проверить Full tests и Build and Delivery.

Full tests дополнительно запускается на dev, чтобы выполнить общую задачу проверки неглавной ветки;
публикация запускается только после успешных тестов main и собирает именно проверенный commit.
