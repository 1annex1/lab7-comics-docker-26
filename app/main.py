import os
from decimal import Decimal
from typing import List

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import Numeric, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://comics:comics@db:5432/comics",
)

engine = create_engine(DATABASE_URL, pool_pre_ping=True)


class Base(DeclarativeBase):
    pass


class Comic(Base):
    __tablename__ = "comics"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200), unique=True)
    author: Mapped[str] = mapped_column(String(200))
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2))


class CartItem(Base):
    __tablename__ = "cart_items"
    id: Mapped[int] = mapped_column(primary_key=True)
    comic_id: Mapped[int]
    quantity: Mapped[int]


class ComicOut(BaseModel):
    id: int
    title: str
    author: str
    price: float

    class Config:
        from_attributes = True


class AddToCartIn(BaseModel):
    comic_id: int
    quantity: int = Field(gt=0)


class CartItemOut(BaseModel):
    comic_id: int
    title: str
    quantity: int
    line_total: float


class CartOut(BaseModel):
    items: List[CartItemOut]
    total: float


app = FastAPI(title="Comics Shop API")


@app.on_event("startup")
def startup() -> None:
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        if session.scalar(select(Comic).limit(1)) is None:
            seed = [
                Comic(title="Spider-Man #1", author="Stan Lee", price=Decimal("9.99")),
                Comic(title="Batman #1", author="Bob Kane", price=Decimal("8.50")),
                Comic(title="X-Men #1", author="Stan Lee", price=Decimal("7.25")),
                Comic(title="Hellboy", author="Mike Mignola", price=Decimal("12.00")),
                Comic(title="Saga Vol.1", author="Brian K. Vaughan", price=Decimal("14.99")),
            ]
            session.add_all(seed)
            session.commit()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/comics", response_model