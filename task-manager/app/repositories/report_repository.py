# המחסנאי של הדוחות

# כאן נותנים למסד לחשב את המספרים, בעזרת COUNT, AVG ו GROUP BY

from app.database import get_connection


# סופרת כמה משימות יש בכל סטטוס
async def count_tasks_by_status():
    conn = await get_connection()
    cursor = await conn.cursor()
    await cursor.execute("SELECT status, COUNT(*) FROM tasks GROUP BY status")
    rows = await cursor.fetchall()
    await cursor.close()
    await conn.close()
    # הופכים את השורות למילון, סטטוס ומספר
    return {r[0]: r[1] for r in rows}


# מחשבת כמה דקות לוקח בממוצע לסגור משימה, רק משימות שכבר נסגרו
async def average_close_minutes():
    conn = await get_connection()
    cursor = await conn.cursor()
    await cursor.execute(
        "SELECT AVG(DATEDIFF(MINUTE, created_at, closed_at) * 1.0) "
        "FROM tasks WHERE closed_at IS NOT NULL"
    )
    row = await cursor.fetchone()
    await cursor.close()
    await conn.close()
    # אם עוד אין משימות סגורות התוצאה ריקה
    if row[0] is None:
        return None
    return float(row[0])


# סופרת כמה משימות כל מפתח לקח, יחד עם השם שלו
async def count_tasks_by_developer():
    conn = await get_connection()
    cursor = await conn.cursor()
    await cursor.execute(
        "SELECT u.username, COUNT(t.id) FROM tasks t "
        "JOIN users u ON t.assigned_to = u.id GROUP BY u.username"
    )
    rows = await cursor.fetchall()
    await cursor.close()
    await conn.close()
    return {r[0]: r[1] for r in rows}