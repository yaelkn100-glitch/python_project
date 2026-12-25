# הטבח של המשתמשים
#
# כאן נמצאים החוקים של משתמשים: הרשמה, התחברות, עריכה ומחיקה
# הסיסמה נשמרת מוצפנת בעזרת bcrypt, ואף פעם לא כמו שהיא

import bcrypt

from app.core.exceptions import NotFoundError, AuthError
from app.core.security import create_token
from app.repositories.user_repository import (
    username_exists, create_user, get_user_by_username,
    get_all_users, get_user_by_id, update_user, user_has_related_data, delete_user
)


# רושמת משתמש חדש, רק אם השם עוד לא תפוס
async def register_user(username, password, full_name, role):
    if await username_exists(username):
        raise ValueError("Username already exists, please choose another one")
    # מצפינים את הסיסמה לפני ששומרים אותה
    password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    return await create_user(username, password_hash, full_name, role)


# בודקת שם וסיסמה, ואם הכול נכון מחזירה טוקן
async def login_user(username, password):
    user = await get_user_by_username(username)
    # אותה הודעה לשם לא קיים ולסיסמה שגויה, כדי לא לגלות אילו שמות קיימים
    if user is None or not bcrypt.checkpw(password.encode(), user["password_hash"].encode()):
        raise AuthError("Invalid username or password")
    return create_token({"sub": str(user["id"]), "role": user["role"]})


# מחזירה את כל המשתמשים
async def list_users():
    return await get_all_users()


# מחזירה משתמש אחד לפי המספר שלו, ואם הוא לא קיים זורקת שגיאה
async def get_user(user_id):
    user = await get_user_by_id(user_id)
    if user is None:
        raise NotFoundError("User not found")
    return user


# עורכת שם מלא ותפקיד, רק אם המשתמש קיים
async def edit_user(user_id, full_name, role):
    if await get_user_by_id(user_id) is None:
        raise NotFoundError("User not found")
    await update_user(user_id, full_name, role)


# מוחקת משתמש, אחרי שבודקים שמותר
async def remove_user(user_id, current_user_id):
    if await get_user_by_id(user_id) is None:
        raise NotFoundError("User not found")
    # מנהל לא מוחק את עצמו, כדי שהמערכת לא תישאר בלי מנהל
    if user_id == current_user_id:
        raise ValueError("You cannot delete yourself")
    # אי אפשר למחוק משתמש שיש לו פרויקטים, משימות או תגובות
    if await user_has_related_data(user_id):
        raise ValueError("User has projects, tasks or comments and cannot be deleted")
    await delete_user(user_id)