"""FastAPI application entry point."""

from contextlib import asynccontextmanager

from typing import Optional
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import and_, or_, select, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from features import models  # noqa: F401 - register models with Base.metadata
from features.database import Base, get_db, get_engine
from features.models import Item, Post
from features.schemas import ItemCreate, ItemResponse, PostsResponse
from features.utils.post import decode_cursor, encode_cursor


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create tables on startup, cleanup on shutdown."""
    engine = get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


app = FastAPI(
    title="Features API",
    description="Python API server with PostgreSQL",
    version="0.1.0",
    lifespan=lifespan,
)

origins = [
    "http://localhost:5173",  # React dev server
    "http://127.0.0.1:5173",
    # add your production frontend domain later
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,          # who can call your API
    allow_credentials=True,         # cookies / auth headers
    allow_methods=["*"],            # GET, POST, PUT, etc.
    allow_headers=["*"],            # Authorization, Content-Type, etc.
)


@app.get("/health")
async def health_check():
    """Basic health check."""
    return {"status": "ok"}


@app.get("/health/db")
async def db_health_check(db: AsyncSession = Depends(get_db)):
    """Check database connectivity."""
    await db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}


@app.get("/")
async def root():
    """Root endpoint."""
    return {"message": "Features API", "docs": "/docs"}


@app.get("/items", response_model=list[ItemResponse])
async def list_items(db: AsyncSession = Depends(get_db)):
    """List all items."""
    result = await db.execute(select(Item))
    items = result.scalars().all()
    return [ItemResponse(id=i.id, name=i.name) for i in items]


@app.post("/items", response_model=ItemResponse)
async def create_item(item: ItemCreate, db: AsyncSession = Depends(get_db)):
    """Create a new item."""
    obj = Item(name=item.name)
    db.add(obj)
    await db.flush()
    await db.refresh(obj)
    return ItemResponse(id=obj.id, name=obj.name)

# Posts

@app.get("/posts", response_model=PostsResponse)
async def get_posts(
    cursor: Optional[str] = None,
    limit: Optional[int] = 20,
    db: AsyncSession = Depends(get_db)
):
    query = (
        select(Post)
        .options(selectinload(Post.author))
        .order_by(Post.created_at.desc(), Post.id.desc())
    )

    if cursor:
        try:
            cursor_data = decode_cursor(cursor)
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid cursor")
        
        query = query.where(
            or_(
                Post.created_at < cursor_data.created_at,
                and_(
                    Post.created_at == cursor_data.created_at,
                    Post.id < cursor_data.id
                )
            )
        )

    query = query.limit(limit + 1)
    
    result = await db.execute(query)
    posts = result.unique().scalars().all()


    has_more = len(posts) > limit
    posts = posts[:limit]

    next_cursor = None
    if has_more and posts:
        next_cursor = encode_cursor(posts[-1])

    return PostsResponse(
        has_more=has_more,
        next_cursor=next_cursor,
        posts=posts
    )