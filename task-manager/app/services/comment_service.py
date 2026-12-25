# הטבח של התגובות

# החוק היחיד: אפשר לכתוב ולקרוא תגובות רק על משימה שקיימת
# את הבדיקה הזאת כבר כתבנו בטבח של המשימות, אז משתמשים בה

from app.repositories.comment_repository import create_comment, get_comments_by_task
from app.services.task_service import get_task


# מוסיפה תגובה למשימה, אם המשימה לא קיימת נזרקת שגיאה
async def add_comment(task_id, content, user_id):
    await get_task(task_id)
    return await create_comment(content, task_id, user_id)


# מחזירה את כל התגובות של משימה, אם המשימה לא קיימת נזרקת שגיאה
async def list_comments(task_id):
    await get_task(task_id)
    return await get_comments_by_task(task_id)