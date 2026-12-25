# המחסנאי של המשימות
# זה המקום היחיד שמדבר עם טבלת tasks במסד
# הוא לא מחליט כלום, רק שומר, מביא ומעדכן



from app.database import get_connection

# כל העמודות של משימה, כתובות פעם אחת כדי לא לחזור עליהן בכל שאילתה
TASK_COLUMNS = "id, title, description, priority, status, due_date, project_id, assigned_to, created_by, created_at, closed_at"


# הופכת שורה מהמסד למילון, לפי הסדר של TASK_COLUMNS
def row_to_task(row):
    return {
        "id": row[0],
        "title": row[1],
        "description": row[2],
        "priority": row[3],
        "status": row[4],
        "due_date": row[5],
        "project_id": row[6],
        "assigned_to": row[7],
        "created_by": row[8],
        "created_at": row[9],
        "closed_at": row[10],
    }


# שומרת משימה חדשה ומחזירה את המספר שלה
# הסטטוס מתחיל open לבד, בזכות ברירת המחדל בטבלה
async def create_task(title, description, priority, due_date, project_id, created_by):
    conn = await get_connection()
    cursor = await conn.cursor()
    await cursor.execute(
        "INSERT INTO tasks (title, description, priority, due_date, project_id, created_by) "
        "OUTPUT INSERTED.id VALUES (?, ?, ?, ?, ?, ?)",
        (title, description, priority, due_date, project_id, created_by)
    )
    row = await cursor.fetchone()
    await conn.commit()
    await cursor.close()
    await conn.close()
    return row[0]


# מביאה את כל המשימות, מהחדשה לישנה
async def get_all_tasks():
    conn = await get_connection()
    cursor = await conn.cursor()
    await cursor.execute(f"SELECT {TASK_COLUMNS} FROM tasks ORDER BY id DESC")
    rows = await cursor.fetchall()
    await cursor.close()
    await conn.close()
    return [row_to_task(r) for r in rows]


# מביאה את המשימות של מפתח אחד
async def get_tasks_by_assignee(user_id):
    conn = await get_connection()
    cursor = await conn.cursor()
    await cursor.execute(
        f"SELECT {TASK_COLUMNS} FROM tasks WHERE assigned_to = ? ORDER BY id DESC",
        (user_id,)
    )
    rows = await cursor.fetchall()
    await cursor.close()
    await conn.close()
    return [row_to_task(r) for r in rows]


# מביאה משימה אחת לפי המספר שלה, ואם אין כזאת מחזירה None
async def get_task_by_id(task_id):
    conn = await get_connection()
    cursor = await conn.cursor()
    await cursor.execute(f"SELECT {TASK_COLUMNS} FROM tasks WHERE id = ?", (task_id,))
    row = await cursor.fetchone()
    await cursor.close()
    await conn.close()
    if row is None:
        return None
    return row_to_task(row)


# מעדכנת את הפרטים של משימה: כותרת, תיאור, עדיפות ותאריך יעד
async def update_task_details(task_id, title, description, priority, due_date):
    conn = await get_connection()
    cursor = await conn.cursor()
    await cursor.execute(
        "UPDATE tasks SET title = ?, description = ?, priority = ?, due_date = ? WHERE id = ?",
        (title, description, priority, due_date, task_id)
    )
    await conn.commit()
    await cursor.close()
    await conn.close()


# מפתח לוקח משימה: הסטטוס הופך ל in_progress ונשמר מי לקח
async def take_task(task_id, user_id):
    conn = await get_connection()
    cursor = await conn.cursor()
    await cursor.execute(
        "UPDATE tasks SET status = 'in_progress', assigned_to = ? WHERE id = ?",
        (user_id, task_id)
    )
    await conn.commit()
    await cursor.close()
    await conn.close()


# משנה רק את הסטטוס של משימה
async def set_task_status(task_id, status):
    conn = await get_connection()
    cursor = await conn.cursor()
    await cursor.execute("UPDATE tasks SET status = ? WHERE id = ?", (status, task_id))
    await conn.commit()
    await cursor.close()
    await conn.close()


# סוגרת משימה: הסטטוס הופך ל closed ונשמר מתי היא נסגרה
async def close_task(task_id):
    conn = await get_connection()
    cursor = await conn.cursor()
    await cursor.execute(
        "UPDATE tasks SET status = 'closed', closed_at = GETDATE() WHERE id = ?",
        (task_id,)
    )
    await conn.commit()
    await cursor.close()
    await conn.close()