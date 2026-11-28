from math import ceil

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from todo.models import TaskModel
from todo.schemas import TaskCreateSchema, TaskPatchSchema, TaskPutSchema


class TaskService:
    @staticmethod
    def list_tasks(db: Session, user_id: int, page: int, page_size: int) -> dict:
        total = db.scalar(select(func.count()).select_from(TaskModel).where(TaskModel.user_id == user_id)) or 0

        items = (
            db.execute(
                select(TaskModel)
                .where(TaskModel.user_id == user_id)
                .order_by(TaskModel.created_date.desc(), TaskModel.id.desc())
                .offset((page - 1) * page_size)
                .limit(page_size)
            )
            .scalars()
            .all()
        )

        pages = ceil(total / page_size) if total else 0
        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "pages": pages,
            "has_next": page < pages,
            "has_prev": page > 1,
        }

    @staticmethod
    def get_task_or_404(db: Session, user_id: int, task_id: int) -> TaskModel:
        statement = select(TaskModel).where(TaskModel.user_id == user_id, TaskModel.id == task_id)
        task_obj = db.execute(statement).scalar_one_or_none()
        if not task_obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found",
            )
        return task_obj

    @staticmethod
    def create_task(db: Session, user_id: int, request: TaskCreateSchema) -> TaskModel:
        task_obj = TaskModel(
            user_id=user_id,
            title=request.title,
            description=request.description,
            is_completed=request.is_completed,
        )
        db.add(task_obj)
        db.commit()
        db.refresh(task_obj)
        return task_obj

    @staticmethod
    def update_task(db: Session, user_id: int, task_id: int, request: TaskPutSchema) -> TaskModel:
        task_obj = TaskService.get_task_or_404(db, user_id, task_id)

        task_obj.title = request.title
        task_obj.description = request.description
        task_obj.is_completed = request.is_completed

        db.commit()
        db.refresh(task_obj)
        return task_obj

    @staticmethod
    def patch_task(db: Session, user_id: int, task_id: int, request: TaskPatchSchema) -> TaskModel:
        task_obj = TaskService.get_task_or_404(db, user_id, task_id)
        update_data = request.model_dump(exclude_unset=True)
        for field in ("title", "is_completed"):
            if field in update_data and update_data[field] is None:
                raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, f"'{field}' cannot be null")
        for key, value in update_data.items():
            setattr(task_obj, key, value)
        db.commit()
        db.refresh(task_obj)
        return task_obj

    @staticmethod
    def delete_task(db: Session, user_id: int, task_id: int) -> None:
        task_obj = TaskService.get_task_or_404(db, user_id, task_id)
        db.delete(task_obj)
        db.commit()
