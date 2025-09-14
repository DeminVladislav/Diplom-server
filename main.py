from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware
from starlette.staticfiles import StaticFiles

from app.routers.book import router as books_router
from app.routers.author import router as authors_router
from app.routers.genre import router as genres_router
from app.routers.user import router as users_router
from app.routers.chat import router as chats_router
from app.routers.favorites import router as favorites_router
from app.routers.auth import router as auth_router
from app.routers.review import router as reviews_router
from app.routers.files import router as files_router
from app.routers.userbook import router as userbook_router

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Или "*" для всех доменов
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")


app.include_router(files_router)
app.include_router(books_router, prefix="/books", tags=["books"])
app.include_router(authors_router, prefix="/authors", tags=["authors"])
app.include_router(genres_router, prefix="/genres", tags=["genres"])
app.include_router(users_router, prefix="/users", tags=["users"])
app.include_router(chats_router, prefix="/chats", tags=["chats"])
app.include_router(favorites_router, prefix="/favorites", tags=["favorites"])
app.include_router(reviews_router, prefix="/reviews", tags=["reviews"])
app.include_router(userbook_router, prefix="/userbooks", tags=["userbooks"])
app.include_router(auth_router, tags=["auth"])

