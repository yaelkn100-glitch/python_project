# הנתב של המשימות
#
# מקבל בקשות, שולח אותן לטבח ומחזיר תשובה
# החוקים עצמם נמצאים בטבח, כאן רק מחברים
# שגיאות מהטבח עוברות לבד לדלפק שב main

from fastapi import APIRouter, Request

from app.core.permissions import admin_only, developer_only
from app.schemas.task_schema import TaskCreate, TaskUpdate
from app.services.task_service import (
    add_task, search_tasks, list_my_tasks, get_task,
    edit_task, start_task, finish_task, approve_task
)

router = APIRouter()


# מנהל יוצר משימה חדשה בתוך פרויקט
@router.post("/tasks", status_code=201)
@admin_only
async def create_task_route(task: TaskCreate, request: Request):
    task_id = await add_task(task.title, task.description, task.priority,
                             task.due_date, task.project_id, request.state.user_id)
    return {"id": task_id}


# כל המשימות, אפשר לסנן לפי סטטוס, עדיפות, משתמש או טקסט בכותרת
@router.get("/tasks")
async def get_tasks_route(status: str | None = None, priority: str | None = None,
                          assigned_to: int | None = None, text: str | None = None):
    return await search_tasks(status, priority, assigned_to, text)


# המשימות שהמפתח המחובר לקח, חייבת להיות לפני הכתובת עם המספר
@router.get("/tasks/my")
@developer_only
async def get_my_tasks_route(request: Request):
    return await list_my_tasks(request.state.user_id)


# משימה אחת לפי המספר שלה
@router.get("/tasks/{task_id}")
async def get_task_route(task_id: int):
    return await get_task(task_id)


# מנהל עורך את הפרטים של משימה
@router.put("/tasks/{task_id}")
@admin_only
async def edit_task_route(task_id: int, task: TaskUpdate, request: Request):
    await edit_task(task_id, task.title, task.description, task.priority, task.due_date)
    return {"message": "Task updated"}


# מפתח לוקח משימה פתוחה
@router.post("/tasks/{task_id}/take")
@developer_only
async def take_task_route(task_id: int, request: Request):
    await start_task(task_id, request.state.user_id)
    return {"message": "Task taken"}


# מפתח מסיים משימה שהוא לקח
@router.post("/tasks/{task_id}/finish")
@developer_only
async def finish_task_route(task_id: int, request: Request):
    await finish_task(task_id, request.state.user_id)
    return {"message": "Task finished"}


# מנהל מאשר משימה שהסתיימה וסוגר אותה
@router.post("/tasks/{task_id}/approve")
@admin_only
async def approve_task_route(task_id: int, request: Request):
    await approve_task(task_id)
    return {"message": "Task approved and closed"}