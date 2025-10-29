"""
Database initialization script
Creates tables and verifies database setup
"""

import logging
from .config import engine, Base, init_database
from . import models

logger = logging.getLogger(__name__)


def create_tables():
    """
    Create all database tables
    """
    try:
        logger.info("Creating database tables...")
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")

        # List all tables
        tables = Base.metadata.tables.keys()
        logger.info(f"Tables created: {list(tables)}")

        return True
    except Exception as e:
        logger.error(f"Error creating tables: {e}")
        return False


def drop_tables():
    """
    Drop all database tables (use with caution!)
    """
    try:
        logger.warning("Dropping all database tables...")
        Base.metadata.drop_all(bind=engine)
        logger.info("All tables dropped successfully")
        return True
    except Exception as e:
        logger.error(f"Error dropping tables: {e}")
        return False


def reset_database():
    """
    Drop and recreate all tables (fresh start)
    """
    logger.warning("Resetting database...")
    drop_tables()
    return create_tables()


if __name__ == "__main__":
    # If run directly, create tables
    logging.basicConfig(level=logging.INFO)
    create_tables()
