from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from app.db import (
    close_pool,
    delete_todo,
    ensure_table,
    fetch_all_todos,
    fetch_todo_by_id,
    init_pool,
    insert_todo,
    update_todo,
)
from app.schemas import TodoCreate, TodoOut, TodoUpdate


@asynccontextmanager
async def lifespan(_: FastAPI):
    await init_pool()
    await ensure_table()
    try:
        yield
    finally:
        await close_pool()


app = FastAPI(title="Todo API", lifespan=lifespan)


@app.post("/todos", response_model=TodoOut, status_code=201)
async def add_todo(payload: TodoCreate) -> TodoOut:
    row = await insert_todo(payload.title, payload.description, payload.day)
    return TodoOut(**row)


@app.get("/todos", response_model=list[TodoOut])
async def get_todos() -> list[TodoOut]:
    rows = await fetch_all_todos()
    return [TodoOut(**row) for row in rows]


@app.get("/todos/{todo_id}", response_model=TodoOut)
async def get_todo(todo_id: int) -> TodoOut:
    row = await fetch_todo_by_id(todo_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    return TodoOut(**row)


@app.put("/todos/{todo_id}", response_model=TodoOut)
async def edit_todo(todo_id: int, payload: TodoUpdate) -> TodoOut:
    if payload.title is None and payload.description is None and payload.day is None:
        raise HTTPException(status_code=400, detail="Provide at least one field to update")

    row = await update_todo(todo_id, payload.title, payload.description, payload.day)
    if row is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    return TodoOut(**row)


@app.delete("/todos/{todo_id}")
async def remove_todo(todo_id: int) -> dict[str, str]:
    deleted = await delete_todo(todo_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Todo not found")
    return {"message": "Todo deleted successfully"}
    