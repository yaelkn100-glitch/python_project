# המחסנאי של התגובות

# זה המקום היחיד שמדבר עם טבלת comments במסד

from app.database import get_connection


# שומרת תגובה חדשה ומחזירה את המספר שלה
async def create_comment(content, task_id, user_id):
    conn = await get_connection()
    cursor = await conn.cursor()
    await cursor.execute(
        "INSERT INTO comments (content, task_id, user_id) OUTPUT INSERTED.id VALUES (?, ?, ?)",
        (content, task_id, user_id)
    )
    row = await cursor.fetchone()
    await conn.commit()
    await cursor.close()
    await conn.close()
    return row[0]


# מביאה את כל התגובות של משימה, מהישנה לחדשה, יחד עם שם הכותב
async def get_comments_by_task(task_id):
    conn = await get_connection()
    cursor = await conn.cursor()
    await cursor.execute(
        "SELECT c.id, c.content, c.user_id, u.username, c.created_at "
        "FROM comments c JOIN users u ON c.user_id = u.id "
        "WHERE c.task_id = ? ORDER BY c.created_at",
        (task_id,)
    )
    rows = await cursor.fetchall()
    await cursor.close()
    await conn.close()
    return [
        {"id": r[0], "content": r[1], "user_id": r[2], "username": r[3], "created_at": r[4]}
        for r in rows
    ]