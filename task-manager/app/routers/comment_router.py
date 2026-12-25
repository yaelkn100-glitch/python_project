# הנתב של התגובות
#
# כל משתמש מחובר יכול לכתוב ולקרוא תגובות
# לכן אין כאן דקורטור של הרשאות
# שגיאות מהטבח עוברות לבד לדלפק שב main

from fastapi import APIRouter, Request

from app.schemas.comment_schema import CommentCreate
from app.services.comment_service import add_comment, list_comments

router = APIRouter()


# כתיבת תגובה חדשה על משימה
@router.post("/tasks/{task_id}/comments", status_code=201)
async def create_comment_route(task_id: int, comment: CommentCreate, request: Request):
    comment_id = await add_comment(task_id, comment.content, request.state.user_id)
    return {"id": comment_id}


# כל התגובות של משימה
@router.get("/tasks/{task_id}/comments")
async def get_comments_route(task_id: int):
    return await list_comments(task_id)