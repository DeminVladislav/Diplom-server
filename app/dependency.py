from app.database import SessionFactory


async def session_dependency():
    async with SessionFactory() as session:
        try:
            yield session
        finally:
            await session.close()
