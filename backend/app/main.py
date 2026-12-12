import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine
from sqlalchemy import event as sa_event
from sqlalchemy.orm import sessionmaker

from app.api import auth, bookings, events
from app.core.clock import utcnow
from app.core.errors import register_error_handlers
from app.models import booking as _booking, event as _event  # noqa: F401  (registers tables)
from app.models.user import Base


def create_app(database_url: str | None = None, now=utcnow) -> FastAPI:
    db_url = database_url or os.getenv("DATABASE_URL", "sqlite:///./app.db")
    engine = create_engine(db_url, connect_args={"check_same_thread": False})

    @sa_event.listens_for(engine, "connect")
    def _enable_foreign_keys(dbapi_connection, _):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(bind=engine)

    app = FastAPI(title="Event Ticket Booking System")
    app.state.SessionLocal = sessionmaker(bind=engine, autoflush=False)
    app.state.now = now  # injectable clock: tests can replace it
    app.add_middleware(
        CORSMiddleware, allow_origins=["http://localhost:5173"],
        allow_methods=["*"], allow_headers=["*"],
    )
    register_error_handlers(app)
    app.include_router(auth.router)
    app.include_router(events.router)
    app.include_router(bookings.router)
    return app


app = create_app()