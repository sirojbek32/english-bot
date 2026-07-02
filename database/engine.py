import os
from sqlalchemy import event
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from config import settings

# Ensure we always use an absolute path for the DB file
_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_DB_FILE = os.path.join(_BASE_DIR, "data", "bot.db")
os.makedirs(os.path.dirname(_DB_FILE), exist_ok=True)
_DB_URL = f"sqlite+aiosqlite:///{_DB_FILE}"

# Async engine yaratamiz
engine = create_async_engine(
    _DB_URL,
    echo=False,  # SQL so'rovlarni logda ko'rish uchun True qilish mumkin
    connect_args={"timeout": 30}  # SQLite locked db xatolarini oldini olish uchun
)

# Sessiyalar generatori
async_session_maker = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# SQLite uchun WAL (Write-Ahead Logging) rejimi va sinxronlikni sozlash
@event.listens_for(engine.sync_engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.execute("PRAGMA synchronous=NORMAL")
    cursor.close()

async def get_db_session():
    """Handlerlar yoki middlewareda ishlatish uchun async sessiya generatori"""
    async with async_session_maker() as session:
        try:
            yield session
        finally:
            await session.close()
