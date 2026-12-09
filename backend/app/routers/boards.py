from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from ..auth import get_current_user
from ..database import get_db
from ..models import Board, Task, User
from ..schemas import BoardCreate, BoardDetailOut, BoardOut, BoardUpdate

router = APIRouter(prefix="/api/boards", tags=["Boards"])


@router.get("", response_model=List[BoardOut])
def get_boards(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    boards = (
        db.query(Board)
        .filter(Board.owner_id == current_user.id, Board.is_archived == False)
        .order_by(Board.updated_at.desc())
        .all()
    )
    return boards


@router.post("", response_model=BoardOut, status_code=status.HTTP_201_CREATED)
def create_board(
    payload: BoardCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    board = Board(
        title=payload.title.strip(),
        description=(payload.description or "").strip(),
        owner_id=current_user.id,
    )
    db.add(board)
    db.commit()
    db.refresh(board)
    return board


@router.get("/{board_id}", response_model=BoardDetailOut)
def get_board_by_id(
    board_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    board = (
        db.query(Board)
        .options(joinedload(Board.tasks))
        .filter(
            Board.id == board_id,
            Board.owner_id == current_user.id,
            Board.is_archived == False,
        )
        .first()
    )
    if not board:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Board not found or unauthorized",
        )
    # Ensure tasks are sorted by column_id and numeric order index
    board.tasks.sort(key=lambda t: (t.column_id, t.order))
    return board


@router.put("/{board_id}", response_model=BoardOut)
def update_board(
    board_id: int,
    payload: BoardUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    board = (
        db.query(Board)
        .filter(
            Board.id == board_id,
            Board.owner_id == current_user.id,
            Board.is_archived == False,
        )
        .first()
    )
    if not board:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Board not found or unauthorized",
        )

    if payload.title is not None:
        board.title = payload.title.strip()
    if payload.description is not None:
        board.description = payload.description.strip()

    db.commit()
    db.refresh(board)
    return board


@router.delete("/{board_id}")
def delete_board(
    board_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    board = (
        db.query(Board)
        .filter(
            Board.id == board_id,
            Board.owner_id == current_user.id,
            Board.is_archived == False,
        )
        .first()
    )
    if not board:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Board not found or unauthorized",
        )

    board.is_archived = True
    db.commit()
    return {"message": "Board archived successfully", "id": board_id}
