from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

DATABASE_ASYNC = "sqlite+aiosqlite:///./chat_bot.db"
DATABASE_SYNC = "sqlite:///./chat_bot.db"

engine = create_async_engine(url=DATABASE_ASYNC, echo=False)
AsyncSessionLocal = async_sessionmaker(bind=engine, expire_on_commit=False)
