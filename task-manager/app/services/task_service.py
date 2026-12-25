# הטבח של המשימות
# כאן נמצאים כל החוקים של משימה
# משימה עוברת את המצבים open ואז in_progress ואז done ואז closed
# אם חוק נשבר זורקים שגיאה, והדלפק שב main מחליט איזה קוד להחזיר

from app.core.exceptions import NotFoundError, NotAllowedError
from app.repositories.project_repository import get_project_by_id
from app.repositories.task_repository import (
    create_task, get_all_tasks, get_tasks_by_assignee, get_task_by_id,
    update_task_details, take_task, set_task_status, close_task
)


# יוצרת משימה חדשה, רק אם הפרויקט שלה קיים
async def add_task(title, description, priority, due_date, project_id, user_id):
    if await get_project_by_id(project_id) is None:
        raise NotFoundError("Project not found")
    return await create_task(title, description, priority, due_date, project_id, user_id)


# מסננת רשימת משימות לפי מה שביקשו, כל סינון לא חובה
# זאת פונקציה רגילה בלי מסד, כדי שיהיה קל לבדוק אותה בטסטים
def filter_tasks(tasks, status=None, priority=None, assigned_to=None, text=None):
    # משאירים רק משימות בסטטוס שביקשו
    if status:
        tasks = list(filter(lambda t: t["status"] == status, tasks))
    # משאירים רק משימות בעדיפות שביקשו
    if priority:
        tasks = list(filter(lambda t: t["priority"] == priority, tasks))
    # משאירים רק משימות של המשתמש שביקשו
    if assigned_to:
        tasks = list(filter(lambda t: t["assigned_to"] == assigned_to, tasks))
    # משאירים רק משימות שהטקסט מופיע בכותרת שלהן, בלי הבדל בין אותיות גדולות לקטנות
    if text:
        tasks = list(filter(lambda t: text.lower() in t["title"].lower(), tasks))
    return tasks


# מביאה את כל המשימות מהמסד ומסננת אותן, ובלי סינון בכלל מחזירה הכול
async def search_tasks(status=None, priority=None, assigned_to=None, text=None):
    tasks = await get_all_tasks()
    return filter_tasks(tasks, status, priority, assigned_to, text)


# מחזירה רק את המשימות שהמשתמש לקח
async def list_my_tasks(user_id):
    return await get_tasks_by_assignee(user_id)


# מחזירה משימה אחת, ואם היא לא קיימת זורקת שגיאה
async def get_task(task_id):
    task = await get_task_by_id(task_id)
    if task is None:
        raise NotFoundError("Task not found")
    return task


# עורכת את הפרטים של משימה, אבל משימה סגורה כבר אי אפשר לערוך
async def edit_task(task_id, title, description, priority, due_date):
    task = await get_task(task_id)
    if task["status"] == "closed":
        raise ValueError("A closed task cannot be edited")
    await update_task_details(task_id, title, description, priority, due_date)


# מפתח לוקח משימה, רק אם היא עדיין פתוחה
async def start_task(task_id, user_id):
    task = await get_task(task_id)
    if task["status"] != "open":
        raise ValueError("Only an open task can be taken")
    await take_task(task_id, user_id)


# מפתח מסיים משימה, רק אם הוא זה שלקח אותה והיא בביצוע
async def finish_task(task_id, user_id):
    task = await get_task(task_id)
    if task["assigned_to"] != user_id:
        raise NotAllowedError("Only the developer who took the task can finish it")
    if task["status"] != "in_progress":
        raise ValueError("Only a task in progress can be finished")
    await set_task_status(task_id, "done")


# מנהל מאשר משימה, רק אם המפתח כבר סיים אותה
async def approve_task(task_id):
    task = await get_task(task_id)
    if task["status"] != "done":
        raise ValueError("Only a finished task can be approved")
    await close_task(task_id)