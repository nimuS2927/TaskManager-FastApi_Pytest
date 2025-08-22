from shared.db_helper import DatabaseHelper
from shared.config import settings


db_backend_helper = DatabaseHelper(url=settings.db_backend.url, echo=settings.db_backend.echo)
