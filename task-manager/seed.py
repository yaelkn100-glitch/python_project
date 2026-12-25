# יצירת נתונים לדוגמה
#
# מריצים פעם אחת בטרמינל: python seed.py
# נוצרים משתמשים, פרויקטים ו 40 משימות עם ערכים רנדומליים
# כדי שיהיה מה לראות בלקוח ומה לנתח במחברת Jupyter
# לכל המשתמשים החדשים הסיסמה היא pass12345

import asyncio
import random
from datetime import datetime, timedelta

from app.database import get_connection
from app.repositories.project_repository import create_project
from app.repositories.task_repository import create_task
from app.repositories.user_repository import username_exists, get_user_by_username
from app.services.user_service import register_user

# המפתחים והצופים שייווצרו, שם משתמש ושם מלא
DEVELOPERS = [("maya", "Maya Katz"), ("tamar", "Tamar Levi"), ("efrat", "Efrat Cohen"), ("hila", "Hila Ben David")]
VIEWERS = [("michal", "Michal Shapiro")]

# הפרויקטים שייווצרו, שם ותיאור
PROJECTS = [
    ("School website", "New website for a high school"),
    ("Library app", "App for borrowing books"),
    ("Clinic booking", "System for booking appointments"),
    ("Food delivery", "App for ordering food from restaurants"),
]

# מילים להרכבת כותרות של משימות
ACTIONS = ["Build", "Fix", "Design", "Test", "Update", "Add"]
THINGS = ["login page", "search bar", "payment form", "user profile", "main menu",
          "contact page", "reports screen", "settings page", "email alerts", "home banner"]


# יוצרת משתמש אם הוא עוד לא קיים, ומחזירה את המספר שלו
async def ensure_user(username, full_name, role):
    if not await username_exists(username):
        await register_user(username, "pass12345", full_name, role)
    user = await get_user_by_username(username)
    return user["id"]


# קובעת למשימה סטטוס, אחראי ותאריכים, כדי שיהיה לה היסטוריה כאילו עבר זמן
async def set_task_history(task_id, status, assigned_to, created_at, closed_at):
    conn = await get_connection()
    cursor = await conn.cursor()
    await cursor.execute(
        "UPDATE tasks SET status = ?, assigned_to = ?, created_at = ?, closed_at = ? WHERE id = ?",
        (status, assigned_to, created_at, closed_at, task_id)
    )
    await conn.commit()
    await cursor.close()
    await conn.close()


# יוצרת את כל הנתונים
async def main():
    admin_id = await ensure_user("rachel", "Rachel Levi", "admin")
    dev_ids = [await ensure_user(u, name, "developer") for u, name in DEVELOPERS]
    for u, name in VIEWERS:
        await ensure_user(u, name, "viewer")

    project_ids = [await create_project(name, desc, admin_id) for name, desc in PROJECTS]

    # בלי מיקרו שניות, כי המסד שומר שעה רק עד אלפיות שנייה
    now = datetime.now().replace(microsecond=0)

    for i in range(40):
        title = f"{random.choice(ACTIONS)} {random.choice(THINGS)}"
        priority = random.choice(["low", "medium", "high"])
        # המשימה נוצרה מתישהו בחודשיים האחרונים
        created_at = now - timedelta(days=random.randint(1, 60), hours=random.randint(0, 23))
        due_date = created_at + timedelta(days=random.randint(3, 30))
        task_id = await create_task(title, None, priority, due_date, random.choice(project_ids), admin_id)

        status = random.choice(["open", "in_progress", "done", "closed"])
        # משימה פתוחה עוד לא נלקחה, לכל השאר יש מפתח אחראי
        assigned_to = None if status == "open" else random.choice(dev_ids)
        closed_at = None
        if status == "closed":
            # נסגרה בין שעתיים ל 10 ימים אחרי שנוצרה, אבל לא אחרי עכשיו
            closed_at = min(created_at + timedelta(hours=random.randint(2, 240)), now)
        await set_task_history(task_id, status, assigned_to, created_at, closed_at)

    print("Seed done: users, 4 projects and 40 tasks were created")


if __name__ == "__main__":
    asyncio.run(main())