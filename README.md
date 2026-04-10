# Todo API (FastAPI + Neon)

Backend-only todo service built with FastAPI and Neon Postgres, managed with `uv`.

## Endpoints

- `POST /todos` to add a todo
- `GET /todos` to get all todos
- `GET /todos/{id}` to get a single todo by id
- `GET /todos/all` to get all todos (alias)
- `PUT /todos/{id}` to update a todo
- `DELETE /todos/{id}` to delete a todo

## Setup

1. Install uv: https://docs.astral.sh/uv/getting-started/installation/
2. Create a virtual environment:
   - `uv venv`
3. Install dependencies:
   - `uv sync`
4. Create your env file:
   - Copy `.env.example` to `.env`
   - Set `NEON_DATABASE_URL` to your Neon connection string

## Run

- `uv run uvicorn app.main:app --reload`

## Example requests

Add:

```bash
curl -X POST "http://127.0.0.1:8000/todos" \
  -H "Content-Type: application/json" \
  -d '{"title":"Buy milk","description":"2 liters"}'
```

Get all:

```bash
curl "http://127.0.0.1:8000/todos"
```

Get by id:

```bash
curl "http://127.0.0.1:8000/todos/1"
```

Get all (alias):

```bash
curl "http://127.0.0.1:8000/todos/all"
```

Update:

```bash
curl -X PUT "http://127.0.0.1:8000/todos/1" \
   -H "Content-Type: application/json" \
   -d '{"title":"Buy bread"}'
```

Delete:

```bash
curl -X DELETE "http://127.0.0.1:8000/todos/1"
```
