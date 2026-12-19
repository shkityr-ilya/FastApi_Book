from uuid import uuid4

from fastapi import FastAPI, HTTPException, Path, Query
from pydantic import BaseModel, Field
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Проект 'BOOKS'", description="Мой проект на FastAPI", version="0.0.1"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[""],  # <путь+порт приложения фронтенд>
    allow_methods=['*']  # методы (get, post и т.д., которые разрешены)
)

books = []


def next_id():
    return max((b["id"] for b in books), default=0) + 1


# получить все книги


@app.get("/books", tags=["Просмотреть все книги"])
async def all_books():
    return books


# получить одну книгу (по id)


@app.get("/book/{book_id}", tags=["Просмотреть одну книгу (по ID)"])
async def one_book(book_id: str = Path(..., min_length=1, max_length=1000, title="Введите ID")):
    for book in books:
        if book["id"] == book_id:
            return book
    raise HTTPException(status_code=404, detail=f"Книга не найдена")


# создать книгу


# ПЕРЕД СОЗДАНИЕМ POST ЗАПРОСА СОЗДАЕМ МОДЕЛЬ ДЛЯ СОЗДАНИЯ КНИГ
class BookBase(BaseModel):
    title: str = Field(..., min_length=5, max_length=250, title="Название")
    author: str = Field(..., min_length=2, max_length=250, title="Автор")
    year: int = Field(..., ge=1000, title="Год выпуска")


# САМ МЕТОД POST
@app.post("/add_book", status_code=201, tags=["Добавить книгу"])
async def book_add(add_book: BookBase):
    data = {
        "id": str(uuid4()),
        "title": add_book.title,
        "author": add_book.author,
        "year": add_book.year,
    }
    books.append(data)
    return {"messages": f"Книга '{add_book.title}' добавлена"}


# найти книгу
@app.get("/search", tags=["Найти книгу"])
async def search_book(
        title: str | None = Query(None, title="Название книги"),
        author: str | None = Query(None, title="Автор книги"),
):
    if title is None and author is None:
        return {"message": "Введите название или автора"}
    found_book = []
    for book in books:
        if title and title.lower() not in book["title"].lower():
            continue
        if author is not None and book["author"].lower() != author.lower():
            continue
        found_book.append(book)
    if not found_book:
        raise HTTPException(status_code=404, detail="Книга не найдена")
    return {"count": len(found_book), "books": found_book}


# изменить книгу
# ПЕРЕД СОЗДАНИЕМ POST ЗАПРОСА СОЗДАЕМ МОДЕЛЬ ДЛЯ ИЗМЕНЕНИЯ КНИГ
class BookUpdate(BaseModel):
    title: str | None = Field(None, min_length=5, max_length=250, title="Название")
    author: str | None = Field(None, min_length=2, max_length=250, title="Автор")
    year: int | None = Field(None, ge=1000, title="Год выпуска")


@app.patch("/book_patch/{book_id}", tags=["Изменить книгу"])
async def book_patch(
        update: BookUpdate,
        book_id: str = Path(..., min_length=1, max_length=1000, title="Введите ID")
):
    for book in books:
        if book["id"] == book_id:
            if update.title is not None:
                book["title"] = update.title
            if update.author is not None:
                book["author"] = update.author
            if update.year is not None:
                book["year"] = update.year
            return book
    raise HTTPException(status_code=404, detail="Книга не найдена")


# удалить книгу


# 1
@app.delete("/book/{book_id}", tags=["Удалить книгу"])
async def book_delete(book_id: str = Path(..., min_length=1, max_length=1000, title="Введите ID")):
    for index, book in enumerate(books):
        if book["id"] == book_id:
            del books[index]
            return f"Книга '{book["title"]}' удалена"
    raise HTTPException(status_code=404, detail="Книга не найдена")


# 2
# @app.delete("/book/{book_id}",
#             tags=["Удалить книгу"])
# async def book_delete(
#         book_id: str = Path(..., min_length=1, max_length=1000, title='Введите ID')
# ):
#     for book in books:
#         if book['id'] == book_id:
#             books.remove(book)
#             return f"Книга '{book["title"]}' удалена"
#     raise HTTPException(status_code=404, detail="Книга не найдена")
