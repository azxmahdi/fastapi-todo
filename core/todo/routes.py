from fastapi import APIRouter, Depends, Path, Query, status
from sqlalchemy.orm import Session

from account.models import UserModel
from dependencies.auth import get_current_user
from dependencies.database import get_db
from todo.schemas import TaskCreateSchema, TaskListResponseSchema, TaskPatchSchema, TaskPutSchema, TaskResponseSchema
from todo.services import TaskService

router = APIRouter(tags=["Tasks"])


@router.get("/tasks", response_model=TaskListResponseSchema)
def task_list(
    page_size: int = Query(default=9, ge=1, le=90),
    page: int = Query(default=1, ge=1, le=100),
    auth_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return TaskService.list_tasks(db, user_id=auth_user.id, page=page, page_size=page_size)


@router.get("/tasks/{task_id}", response_model=TaskResponseSchema)
def task_detail(
    task_id: int = Path(ge=1),
    auth_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return TaskService.get_task_or_404(db, auth_user.id, task_id)


@router.post(
    "/tasks",
    response_model=TaskResponseSchema,
    status_code=status.HTTP_201_CREATED,
)
def task_create(
    request: TaskCreateSchema,
    auth_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return TaskService.create_task(db, auth_user.id, request)


@router.put("/tasks/{task_id}", response_model=TaskResponseSchema)
def task_update(
    request: TaskPutSchema,
    task_id: int = Path(ge=1),
    auth_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return TaskService.update_task(db, auth_user.id, task_id, request)


@router.patch("/tasks/{task_id}", response_model=TaskResponseSchema)
def task_patch(
    request: TaskPatchSchema,
    task_id: int = Path(ge=1),
    auth_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return TaskService.patch_task(db, auth_user.id, task_id, request)


@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def task_delete(
    task_id: int = Path(ge=1),
    auth_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    TaskService.delete_task(db, auth_user.id, task_id)
