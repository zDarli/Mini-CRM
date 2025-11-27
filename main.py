from __future__ import annotations

from fastapi import FastAPI

from db import Base, engine
from api import operators, sources, contacts, leads


# Создаём таблицы, если их ещё нет
Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="CRM Routing Test Task",
    version="1.0.0",
)


# Подключаем роутеры
app.include_router(operators.router)
app.include_router(sources.router)
app.include_router(contacts.router)
app.include_router(leads.router)


@app.get("/")
def root():
    return {"status": "ok"}
