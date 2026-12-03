# DONut - продажа пончиков для бизнеса

# Запуск

## Бэкенд

> Не забудьте настроить env! Example лежит в /server

```
python -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt

cp .env.example .env

uvicorn app.main:app --reload
```

Swagger доступен по этому пути:
`http://127.0.0.1:8000/docs`

### Для заполнения демо-данными (без фото) используется эта команда:
`python -m app.seed`
или с заказами
`python -m app.seed --with-orders`

> Если установлено PRODUCTION, то скрипт не запустится, используйте флаг `--force`

> --update-existing - обновит текущие значения