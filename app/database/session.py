from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config.settings import Settings

engine = create_engine(Settings().database_url, pool_pre_ping=True)

SessionFactory = sessionmaker(engine)
