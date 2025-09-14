from datetime import datetime

from sqlalchemy import String, Text, ForeignKey, Boolean
from sqlalchemy.orm import mapped_column, Mapped, relationship
from .database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    email: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    hashed_password: Mapped[bytes]
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False)

    favorite_books: Mapped[list["Book"]] = relationship(secondary="user_library_association", back_populates="users_who_favorited")
    chats: Mapped[list["ChatParticipant"]] = relationship(back_populates="user")
    messages: Mapped[list["Message"]] = relationship(back_populates="sender")
    reviews: Mapped[list["Review"]] = relationship(back_populates="user")
    send_by_user: Mapped[list["UserBook"]] = relationship(back_populates="send_by")


class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    publication_year: Mapped[int | None]
    image_url: Mapped[str | None] = mapped_column(String(255))
    text_url: Mapped[str | None] = mapped_column(String(255))

    authors: Mapped[list["Author"]] = relationship(secondary="book_author_association", back_populates="books")
    genres: Mapped[list["Genre"]] = relationship(secondary="book_genre_association", back_populates="books")
    users_who_favorited: Mapped[list["User"]] = relationship(secondary="user_library_association", back_populates="favorite_books")
    reviews: Mapped[list["Review"]] = relationship(back_populates="book")


class Review(Base):
    __tablename__ = "reviews"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    content: Mapped[str] = mapped_column(String(255))
    rating: Mapped[int] = mapped_column(nullable=False)  # Оценка от 1 до 5
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    # Связь с пользователем
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    user: Mapped["User"] = relationship(back_populates="reviews")

    # Связь с книгой
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"))
    book: Mapped["Book"] = relationship(back_populates="reviews")


class Author(Base):
    __tablename__ = "authors"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    biography: Mapped[str | None] = mapped_column(Text)
    image_url: Mapped[str | None] = mapped_column(String(255))

    books: Mapped[list["Book"]] = relationship(secondary="book_author_association", back_populates="authors")


class Genre(Base):
    __tablename__ = "genres"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)

    books: Mapped[list["Book"]] = relationship(secondary="book_genre_association", back_populates="genres")


class Chat(Base):
    __tablename__ = "chats"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    participants: Mapped[list["ChatParticipant"]] = relationship("ChatParticipant", back_populates="chat",
                                                                 cascade="all, delete-orphan", passive_deletes=True)
    messages: Mapped[list["Message"]] = relationship("Message", back_populates="chat", cascade="all, delete-orphan",
                                                     passive_deletes=True)


class Message(Base):
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    sent_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    is_read: Mapped[bool] = mapped_column(default=False)

    # Связь с пользователем и чатом
    sender_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    chat_id: Mapped[int] = mapped_column(ForeignKey("chats.id",  ondelete="CASCADE"))

    sender: Mapped["User"] = relationship(back_populates="messages")
    chat: Mapped["Chat"] = relationship(back_populates="messages")


class UserBook(Base):
    __tablename__ = "userbooks"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    publication_year: Mapped[int | None]
    authors_info: Mapped[str | None] = mapped_column(String(500))
    genres_info: Mapped[str | None] = mapped_column(String(500))
    pdf_url: Mapped[str | None] = mapped_column(String(255))

    sender_id: Mapped[int] = mapped_column(ForeignKey("users.id"))

    send_by: Mapped["User"] = relationship(back_populates="send_by_user")


class ChatParticipant(Base):
    __tablename__ = "chat_participants"

    chat_id: Mapped[int] = mapped_column(ForeignKey("chats.id", ondelete="CASCADE"), primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), primary_key=True)

    user: Mapped["User"] = relationship(back_populates="chats")
    chat: Mapped["Chat"] = relationship(back_populates="participants")


class BookAuthorAssociation(Base):
    __tablename__ = "book_author_association"

    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"), primary_key=True)
    author_id: Mapped[int] = mapped_column(ForeignKey("authors.id"), primary_key=True)


class BookGenreAssociation(Base):
    __tablename__ = "book_genre_association"

    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"), primary_key=True)
    genre_id: Mapped[int] = mapped_column(ForeignKey("genres.id"), primary_key=True)


class UserLibraryAssociation(Base):
    __tablename__ = "user_library_association"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"), primary_key=True)