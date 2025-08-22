from pydantic import ConfigDict
from uuid import UUID


class IDMixin:
    id: int


class UUIDMixin:
    id: UUID


class FromAttrMixin:
    model_config = ConfigDict(
        from_attributes=True,
    )
