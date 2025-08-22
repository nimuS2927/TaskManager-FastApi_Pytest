from typing import List, Tuple, Optional
from pathlib import Path
from pydantic import model_validator, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from urllib.parse import quote_plus

BASE_DIR: Path = Path(__file__).resolve().parent.parent


class CommonSettings(BaseSettings):
    DEBUG: bool = False

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        extra="ignore",
        case_sensitive=False,
    )


class _BaseDatabaseSettings(BaseSettings):
    engine: str = "sqlite"
    url: Optional[str] = None
    echo: Optional[bool] = False

    name: str = "db.sqlite3"
    user: Optional[str] = None
    password: Optional[str] = None
    host: Optional[str] = None
    port: Optional[str] = None

    path_to_database_dir: Optional[Path] = None
    path_to_database: Optional[Path] = None

    def get_default_database_dir(self) -> Path:
        raise NotImplementedError(
            "Нужно реализовать get_default_database_dir в подклассе"
        )

    @model_validator(mode="after")
    def configure_db_paths(self):
        if not self.path_to_database_dir or self.path_to_database_dir == Path("../.."):
            self.path_to_database_dir = self.get_default_database_dir()
            self.path_to_database = self.path_to_database_dir / self.name
            self.path_to_database_dir.mkdir(parents=True, exist_ok=True)
        return self

    @model_validator(mode="after")
    def validate_db_settings(self):
        if self.engine == "sqlite":
            self.url = f"sqlite+aiosqlite:///{self.path_to_database}"
        elif self.engine == "postgresql":
            options = quote_plus("-c timezone=utc")
            if not all([self.user, self.password, self.host, self.port]):
                raise ValueError("PostgreSQL требует user, password, host и port")
            self.url = (
                f"postgresql+psycopg://"
                + f"{self.user}:{self.password}@{self.host}:{self.port}/{self.name}"
                + f"?options={options}"
            )
        else:
            raise ValueError("Поддерживаются только sqlite и postgresql")
        return self


class DatabaseBackendSettings(_BaseDatabaseSettings):

    def get_default_database_dir(self) -> Path:
        if self.engine == "postgresql":
            return BASE_DIR / "backend" / "database" / "pgdata"
        else:
            return BASE_DIR / "backend" / "database"

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        extra="ignore",
        case_sensitive=False,
        env_prefix="DB_BACKEND_",
    )


class TaskApi(CommonSettings):
    prefix: Optional[str] = "/tasks"
    get_list_by_status_label: Optional[str] = prefix + "/status/{status_label}/"
    get_by_uuid: Optional[str] = prefix + "/{uuid}/"
    get_all: Optional[str] = prefix + "/"
    post: Optional[str] = prefix + "/"
    patch: Optional[str] = prefix + "/{uuid}/"
    delete: Optional[str] = prefix + "/{uuid}/"


class TaskStatusApi(CommonSettings):
    prefix: Optional[str] = "/statuses"
    get_by_id: Optional[str] = prefix + "/{pk}/"
    get_by_label: Optional[str] = prefix + "/label/"
    get_all: Optional[str] = prefix + "/"
    post: Optional[str] = prefix + "/"
    patch: Optional[str] = prefix + "/{pk}/"
    delete: Optional[str] = prefix + "/{pk}/"


class BackendApi(CommonSettings):
    prefix: Optional[str] = "/api"
    tasks: TaskApi = TaskApi()
    statuses: TaskStatusApi = TaskStatusApi()


class ApiSettings:
    def __init__(self):
        self.backend = BackendApi()


class ProjectSettings(CommonSettings):
    stmt_visible: bool = False


class AppSettings:
    def __init__(self):
        self.project_settings = ProjectSettings()
        self.db_backend = DatabaseBackendSettings()
        self.api = ApiSettings()


settings = AppSettings()
