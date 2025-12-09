from typing import Generator, Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlmodel import SQLModel, Session, create_engine, select

from models import Item, ItemCreate
from compute import compute_similarity, shutdown_executor


# ---- Database setup ----
DATABASE_URL = "sqlite:///./database.db"
engine = create_engine(
    DATABASE_URL,
    echo=False,
    connect_args={"check_same_thread": False},
)


def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session


# ---- Lifespan (startup + shutdown) ----
@asynccontextmanager
async def lifespan(app: FastAPI):
    # startup
    SQLModel.metadata.create_all(engine)
    yield
    # shutdown
    try:
        shutdown_executor()
    except Exception:
        pass


# ---- App ----
app = FastAPI(
    title="HighPerf App",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)


# ---- Item endpoints ----
@app.post("/items/", response_model=Item)
def create_item(item_in: ItemCreate, session: Session = Depends(get_session)):
    item = Item(name=item_in.name, vector=item_in.vector)
    session.add(item)
    session.commit()
    session.refresh(item)
    return item


@app.get("/items/{item_id}", response_model=Item)
def read_item(item_id: int, session: Session = Depends(get_session)):
    statement = select(Item).where(Item.id == item_id)
    result = session.exec(statement).first()
    if not result:
        raise HTTPException(status_code=404, detail="Item not found")
    return result


@app.get("/items/", response_model=list[Item])
def list_items(
    limit: Optional[int] = 100,
    session: Session = Depends(get_session),
):
    statement = select(Item).limit(limit)
    results = session.exec(statement).all()
    return results


# ---- Similarity endpoints ----
@app.get("/similarity")
async def similarity(vec1: str, vec2: str):
    score = await compute_similarity(vec1, vec2)
    return {"similarity": score}


@app.get("/similarity/items")
async def similarity_between_items(
    item_a: int,
    item_b: int,
    session: Session = Depends(get_session),
):
    stmt = select(Item).where(Item.id.in_([item_a, item_b]))
    found = session.exec(stmt).all()

    id_map = {it.id: it for it in found}
    if item_a not in id_map or item_b not in id_map:
        raise HTTPException(status_code=404, detail="One or both items not found")

    vec1 = id_map[item_a].vector
    vec2 = id_map[item_b].vector
    score = await compute_similarity(vec1, vec2)
    return {"item_a": item_a, "item_b": item_b, "similarity": score}


# ---- Root ----
@app.get("/")
def root():
    # Redirect to /docs
    return RedirectResponse(url="/docs")


@app.get("/ping")
def ping():
    return {"pong": True}


# ---- Run directly ----
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
