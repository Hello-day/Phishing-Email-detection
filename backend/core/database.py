"""
Database configuration and connection management for PostgreSQL
Async SQLAlchemy setup with connection pooling and session management
"""

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from sqlalchemy.pool import NullPool
from contextlib import asynccontextmanager
from typing import AsyncGenerator
import logging

from .config import get_settings

# Get settings
settings = get_settings()

# Configure logging
logger = logging.getLogger(__name__)

class Base(DeclarativeBase):
    """Base class for all database models"""
    pass

# Create async engine with conditional pooling
if settings.DATABASE_URL.startswith("sqlite"):
    # SQLite doesn't support connection pooling in the same way
    engine = create_async_engine(
        settings.DATABASE_URL,
        poolclass=NullPool,  # Use NullPool for SQLite
        echo=settings.DEBUG,  # Log SQL in debug mode
    )
else:
    # PostgreSQL and other databases with connection pooling
    engine = create_async_engine(
        settings.DATABASE_URL,
        pool_size=settings.DATABASE_POOL_SIZE,
        max_overflow=settings.DATABASE_MAX_OVERFLOW,
        pool_pre_ping=True,  # Validate connections before use
        echo=settings.DEBUG,  # Log SQL queries in debug mode
    )

# Create async session factory
async_session = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False
)

async def init_db() -> None:
    """
    Initialize database tables
    Should be called on application startup
    """
    try:
        # Import all models to ensure they are registered
        from backend.models import user, security, audit, ai_model
        
        async with engine.begin() as conn:
            # Create all tables
            await conn.run_sync(Base.metadata.create_all)
            logger.info("Database tables created successfully")
            
    except Exception as e:
        logger.error(f"Error initializing database: {e}")
        raise

async def close_db() -> None:
    """
    Close database connections
    Should be called on application shutdown
    """
    try:
        await engine.dispose()
        logger.info("Database connections closed successfully")
    except Exception as e:
        logger.error(f"Error closing database connections: {e}")

@asynccontextmanager
async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Async context manager for database sessions
    Ensures proper session cleanup and error handling
    """
    async with async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception as e:
            await session.rollback()
            logger.error(f"Database session error: {e}")
            raise
        finally:
            await session.close()

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency function for FastAPI to inject database sessions
    """
    async with get_db_session() as session:
        yield session

class DatabaseHealthCheck:
    """Database health check utilities"""
    
    @staticmethod
    async def check_connection() -> bool:
        """
        Check if database connection is healthy
        Returns True if connection is successful, False otherwise
        """
        try:
            async with get_db_session() as session:
                # Simple query to test connection
                result = await session.execute("SELECT 1")
                return result.scalar() == 1
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return False
    
    @staticmethod
    async def get_connection_info() -> dict:
        """
        Get database connection information for monitoring
        """
        try:
            async with get_db_session() as session:
                # Get database version and other info
                result = await session.execute("SELECT version()")
                version = result.scalar()
                
                return {
                    "status": "healthy",
                    "version": version,
                    "pool_size": engine.pool.size(),
                    "checked_out_connections": engine.pool.checkedout(),
                    "overflow": engine.pool.overflow(),
                }
        except Exception as e:
            logger.error(f"Error getting database info: {e}")
            return {
                "status": "unhealthy",
                "error": str(e)
            }

# Export commonly used items
__all__ = [
    "Base",
    "engine", 
    "async_session",
    "get_db",
    "get_db_session",
    "init_db",
    "close_db",
    "DatabaseHealthCheck"
] 