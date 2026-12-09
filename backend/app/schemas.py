from datetime import datetime
from typing import List, Literal, Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ---------- Auth Schemas ----------
class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    created_at: datetime


class AuthResponse(BaseModel):
    token: str
    token_type: str = "bearer"
    user: UserOut


# ---------- Task Schemas ----------
PriorityType = Literal["Low", "Medium", "High"]
ColumnType = Literal["todo", "inprogress", "done"]


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = ""
    priority: PriorityType = "Medium"
    column_id: ColumnType = "todo"
    board_id: int
    due_date: Optional[datetime] = None


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    priority: Optional[PriorityType] = None
    column_id: Optional[ColumnType] = None
    due_date: Optional[datetime] = None


class TaskMove(BaseModel):
    destination_column_id: ColumnType
    new_order: int = Field(..., ge=0)


class TaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    priority: str
    column_id: str
    order: int
    due_date: Optional[datetime] = None
    board_id: int
    created_at: datetime
    updated_at: datetime


# ---------- Board Schemas ----------
class ColumnMeta(BaseModel):
    id: ColumnType
    title: str
    order: int


class BoardCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = ""


class BoardUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None


class BoardOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    owner_id: int
    is_archived: bool
    created_at: datetime
    updated_at: datetime
    columns: List[ColumnMeta] = [
        ColumnMeta(id="todo", title="To Do", order=0),
        ColumnMeta(id="inprogress", title="In Progress", order=1),
        ColumnMeta(id="done", title="Done", order=2),
    ]


class BoardDetailOut(BoardOut):
    tasks: List[TaskOut] = []
