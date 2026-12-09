from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..auth import get_current_user
from ..database import get_db
from ..models import Board, Task, User
from ..schemas import TaskCreate, TaskMove, TaskOut, TaskUpdate

router = APIRouter(prefix="/api/tasks", tags=["Tasks"])


def _verify_board_owner(db: Session, board_id: int, user_id: int) -> Board:
    board = (
        db.query(Board)
        .filter(Board.id == board_id, Board.owner_id == user_id, Board.is_archived == False)
        .first()
    )
    if not board:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Board not found or unauthorized",
        )
    return board


@router.post("", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _verify_board_owner(db, payload.board_id, current_user.id)

    highest = (
        db.query(Task)
        .filter(Task.board_id == payload.board_id, Task.column_id == payload.column_id)
        .order_by(Task.order.desc())
        .first()
    )
    next_order = (highest.order + 1) if highest else 0

    task = Task(
        title=payload.title.strip(),
        description=(payload.description or "").strip(),
        priority=payload.priority,
        column_id=payload.column_id,
        board_id=payload.board_id,
        order=next_order,
        due_date=payload.due_date,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@router.put("/{task_id}", response_model=TaskOut)
def update_task(
    task_id: int,
    payload: TaskUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    _verify_board_owner(db, task.board_id, current_user.id)

    if payload.title is not None:
        task.title = payload.title.strip()
    if payload.description is not None:
        task.description = payload.description.strip()
    if payload.priority is not None:
        task.priority = payload.priority
    if payload.column_id is not None:
        task.column_id = payload.column_id
    if payload.due_date is not None:
        task.due_date = payload.due_date

    db.commit()
    db.refresh(task)
    return task


@router.patch("/{task_id}/move", response_model=TaskOut)
def move_task(
    task_id: int,
    payload: TaskMove,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    _verify_board_owner(db, task.board_id, current_user.id)

    source_col = task.column_id
    dest_col = payload.destination_column_id
    old_order = task.order
    new_order = payload.new_order

    if source_col == dest_col:
        if old_order != new_order:
            if new_order > old_order:
                db.query(Task).filter(
                    Task.board_id == task.board_id,
                    Task.column_id == source_col,
                    Task.order > old_order,
                    Task.order <= new_order,
                ).update({Task.order: Task.order - 1}, synchronize_session=False)
            else:
                db.query(Task).filter(
                    Task.board_id == task.board_id,
                    Task.column_id == source_col,
                    Task.order >= new_order,
                    Task.order < old_order,
                ).update({Task.order: Task.order + 1}, synchronize_session=False)
    else:
        # Close gap in source column
        db.query(Task).filter(
            Task.board_id == task.board_id,
            Task.column_id == source_col,
            Task.order > old_order,
        ).update({Task.order: Task.order - 1}, synchronize_session=False)

        # Open space in destination column
        db.query(Task).filter(
            Task.board_id == task.board_id,
            Task.column_id == dest_col,
            Task.order >= new_order,
        ).update({Task.order: Task.order + 1}, synchronize_session=False)

    task.column_id = dest_col
    task.order = new_order
    db.commit()
    db.refresh(task)
    return task


@router.delete("/{task_id}")
def delete_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    _verify_board_owner(db, task.board_id, current_user.id)

    db.query(Task).filter(
        Task.board_id == task.board_id,
        Task.column_id == task.column_id,
        Task.order > task.order,
    ).update({Task.order: Task.order - 1}, synchronize_session=False)

    db.delete(task)
    db.commit()
    return {"message": "Task deleted successfully", "id": task_id}
