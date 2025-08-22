import enum
import uuid
from typing import List

from sqlalchemy import Integer, String, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


# class TaskStatus(enum.Enum):
#     CREATED = "created"
#     IN_PROGRESS = "in_progress"
#     DONE = "done"


class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(String, nullable=True)
    status_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('task_statuses.id'),
        nullable=False
    )
    status: Mapped['TaskStatus'] = relationship(
        'TaskStatus',
        back_populates='tasks',
        uselist=False
    )

    def __repr__(self) -> str:
        return f"<Task(id={self.id}, title={self.title}, status={self.status.value})>"


class TaskStatus(Base):
    __tablename__ = 'task_statuses'

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True
    )
    label: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    tasks: Mapped[List[Task]] = relationship(
        'Task',
        back_populates='status',
        uselist=True,
        cascade='all, delete-orphan'
    )
