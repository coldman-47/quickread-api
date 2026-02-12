from pydantic import BaseModel

class BookBase(BaseModel):
    title: str
    author: str | None = None
    summary: str | None = None
    subjects: str | None = None
    cover_image: str | None = None    # <-- ajouté

class BookCreate(BookBase):
    content: str
    download_count: int = 0

class BookResponse(BookBase):
    id: int
    word_count: int
    download_count: int

    class Config:
        orm_mode = True