# המחסנאי של הפרויקטים
# זה המקום היחיד שמדבר עם טבלת projects במסד
# הוא לא מחליט כלום, רק שומר ומביא

from app.database import get_connection


# שומרת פרויקט חדש ומחזירה את המספר שהמסד נתן לו
async def create_project(name, description, created_by):
    conn = await get_connection()
    cursor = await conn.cursor()
    # מכניסים את הפרויקט ומבקשים מהמסד להחזיר את המספר החדש
    await cursor.execute(
        "INSERT INTO projects (name, description, created_by) OUTPUT INSERTED.id VALUES (?, ?, ?)",
        (name, description, created_by)
    )
    row = await cursor.fetchone()
    # שומרים את השינוי במסד
    await conn.commit()
    await cursor.close()
    await conn.close()
    return row[0]


# מביאה את כל הפרויקטים, מהחדש לישן
async def get_all_projects():
    conn = await get_connection()
    cursor = await conn.cursor()
    await cursor.execute(
        "SELECT id, name, description, created_by, created_at FROM projects ORDER BY id DESC"
    )
    # מביאים את כל השורות ולא רק אחת
    rows = await cursor.fetchall()
    await cursor.close()
    await conn.close()
    # הופכים כל שורה למילון, כדי שיהיה ברור מה כל ערך
    return [
        {"id": r[0], "name": r[1], "description": r[2], "created_by": r[3], "created_at": r[4]}
        for r in rows
    ]


# מביאה פרויקט אחד לפי המספר שלו, ואם אין כזה מחזירה None
async def get_project_by_id(project_id):
    conn = await get_connection()
    cursor = await conn.cursor()
    await cursor.execute(
        "SELECT id, name, description, created_by, created_at FROM projects WHERE id = ?",
        (project_id,)
    )
    row = await cursor.fetchone()
    await cursor.close()
    await conn.close()
    if row is None:
        return None
    return {"id": row[0], "name": row[1], "description": row[2], "created_by": row[3], "created_at": row[4]}