# המחסנאי של המשתמשים
#
# זה המקום היחיד שמדבר עם טבלת users במסד
# הוא לא מחליט כלום ולא בודק חוקים, רק מביא, שומר, מעדכן ומוחק
# את ההחלטות עושה הטבח

from app.database import get_connection


# בודקת אם כבר קיים משתמש עם השם הזה
async def username_exists(username):
    conn = await get_connection()
    cursor = await conn.cursor()
    await cursor.execute("SELECT COUNT(*) FROM users WHERE username = ?", (username,))
    row = await cursor.fetchone()
    await cursor.close()
    await conn.close()
    return row[0] > 0


# שומרת משתמש חדש ומחזירה את המספר שלו
async def create_user(username, password_hash, full_name, role):
    conn = await get_connection()
    cursor = await conn.cursor()
    await cursor.execute(
        "INSERT INTO users (username, password_hash, full_name, role) "
        "OUTPUT INSERTED.id VALUES (?, ?, ?, ?)",
        (username, password_hash, full_name, role)
    )
    row = await cursor.fetchone()
    await conn.commit()
    await cursor.close()
    await conn.close()
    return row[0]


# מביאה משתמש לפי שם המשתמש, בשביל ההתחברות
# כאן כן מביאים את הסיסמה המוצפנת, כי צריך לבדוק אותה
async def get_user_by_username(username):
    conn = await get_connection()
    cursor = await conn.cursor()
    await cursor.execute("SELECT id, password_hash, role FROM users WHERE username = ?", (username,))
    row = await cursor.fetchone()
    await cursor.close()
    await conn.close()
    if row is None:
        return None
    return {"id": row[0], "password_hash": row[1], "role": row[2]}


# מביאה את כל המשתמשים, בלי הסיסמה המוצפנת
async def get_all_users():
    conn = await get_connection()
    cursor = await conn.cursor()
    await cursor.execute("SELECT id, username, full_name, role, created_at FROM users ORDER BY id")
    rows = await cursor.fetchall()
    await cursor.close()
    await conn.close()
    return [
        {"id": r[0], "username": r[1], "full_name": r[2], "role": r[3], "created_at": r[4]}
        for r in rows
    ]


# מביאה משתמש אחד לפי המספר שלו, ואם אין כזה מחזירה None
async def get_user_by_id(user_id):
    conn = await get_connection()
    cursor = await conn.cursor()
    await cursor.execute(
        "SELECT id, username, full_name, role, created_at FROM users WHERE id = ?",
        (user_id,)
    )
    row = await cursor.fetchone()
    await cursor.close()
    await conn.close()
    if row is None:
        return None
    return {"id": row[0], "username": row[1], "full_name": row[2], "role": row[3], "created_at": row[4]}


# משנה את השם המלא ואת התפקיד של משתמש
async def update_user(user_id, full_name, role):
    conn = await get_connection()
    cursor = await conn.cursor()
    await cursor.execute(
        "UPDATE users SET full_name = ?, role = ? WHERE id = ?",
        (full_name, role, user_id)
    )
    await conn.commit()
    await cursor.close()
    await conn.close()


# בודקת אם למשתמש יש פרויקטים, משימות או תגובות שקשורים אליו
async def user_has_related_data(user_id):
    conn = await get_connection()
    cursor = await conn.cursor()
    await cursor.execute(
        "SELECT (SELECT COUNT(*) FROM projects WHERE created_by = ?) "
        "+ (SELECT COUNT(*) FROM tasks WHERE created_by = ? OR assigned_to = ?) "
        "+ (SELECT COUNT(*) FROM comments WHERE user_id = ?)",
        (user_id, user_id, user_id, user_id)
    )
    row = await cursor.fetchone()
    await cursor.close()
    await conn.close()
    return row[0] > 0


# מוחקת משתמש לפי המספר שלו
async def delete_user(user_id):
    conn = await get_connection()
    cursor = await conn.cursor()
    await cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
    await conn.commit()
    await cursor.close()
    await conn.close()