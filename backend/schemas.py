from typing import Optional, List

from pydantic import BaseModel

from shared.schemas_mixins import IDMixin, FromAttrMixin, UUIDMixin


class STaskStatusID(BaseModel, IDMixin, FromAttrMixin):
    pass


class STaskStatusAddOrUpdate(BaseModel, FromAttrMixin):
    label: str


class STaskStatusPartialUpdate(BaseModel, FromAttrMixin):
    label: Optional[str] = None


class STaskStatusResponse(BaseModel, IDMixin, FromAttrMixin):
    label: str


class STaskStatusListResponse(BaseModel, FromAttrMixin):
    data: List[STaskStatusResponse]


class STaskUUID(BaseModel, UUIDMixin, FromAttrMixin):
    pass


class STaskAddOrUpdate(BaseModel, FromAttrMixin):
    title: str
    description: Optional[str] = None
    status_id: int


class STaskPartialUpdate(BaseModel, FromAttrMixin):
    title: Optional[str] = None
    description: Optional[str] = None
    status_id: Optional[int] = None


class STaskResponse(BaseModel, UUIDMixin, FromAttrMixin):
    title: str
    description: Optional[str] = None
    status_id: int


class STaskWithStatusResponse(BaseModel, UUIDMixin, FromAttrMixin):
    title: str
    description: Optional[str] = None
    status: STaskStatusResponse


class STaskListResponse(BaseModel, FromAttrMixin):
    data: List[STaskResponse]


class STaskWithStatusListResponse(BaseModel, FromAttrMixin):
    data: List[STaskWithStatusResponse]
