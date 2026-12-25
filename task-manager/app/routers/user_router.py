# הנתב של המשתמשים
#
# מקבל בקשות שקשורות למשתמשים, שולח אותן לטבח ומחזיר תשובה
# שגיאות מהטבח עוברות לבד לדלפק שב main
#
# הכתובות:
# POST /users יצירת משתמש חדש, רק למנהל
# GET /users רשימת כל המשתמשים, רק למנהל
# PUT /users עם מספר, עריכת משתמש, רק למנהל
# DELETE /users עם מספר, מחיקת משתמש, רק למנהל
# POST /login התחברות, מחזירה cookie עם טוקן
# POST /logout התנתקות, מוחקת את ה cookie
# GET /me מי מחובר עכשיו

from fastapi import APIRouter, Request, Response

from app.core.permissions import admin_only
from app.schemas.user_schema import UserCreate, UserLogin, UserUpdate
from app.services.user_service import (
    register_user, login_user, list_users, edit_user, remove_user, get_user
)

router = APIRouter()


# מנהל יוצר משתמש חדש
@router.post("/users", status_code=201)
@admin_only
async def add_user(user: UserCreate, request: Request):
    new_id = await register_user(user.username, user.password, user.full_name, user.role)
    return {"id": new_id}


# מנהל רואה את כל המשתמשים
@router.get("/users")
@admin_only
async def get_users_route(request: Request):
    return await list_users()


# מנהל עורך שם מלא ותפקיד של משתמש
@router.put("/users/{user_id}")
@admin_only
async def edit_user_route(user_id: int, user: UserUpdate, request: Request):
    await edit_user(user_id, user.full_name, user.role)
    return {"message": "User updated"}


# מנהל מוחק משתמש
@router.delete("/users/{user_id}")
@admin_only
async def delete_user_route(user_id: int, request: Request):
    await remove_user(user_id, request.state.user_id)
    return {"message": "User deleted"}


# התחברות: הטבח בודק שם וסיסמה, ושומרים את הטוקן ב cookie
@router.post("/login")
async def login(user: UserLogin, response: Response):
    token = await login_user(user.username, user.password)
    # שומרים את הטוקן ב cookie מוגן, והדפדפן ישלח אותו לבד בכל בקשה
    response.set_cookie(key="Authorization", value=token, httponly=True, secure=False, samesite="lax")
    return {"message": "Login successful"}


# התנתקות: מוחקים את ה cookie עם הטוקן
@router.post("/logout")
async def logout(response: Response):
    response.delete_cookie("Authorization")
    return {"message": "Logout successful"}


# מי מחובר עכשיו, כדי שהלקוח ידע מה להציג
@router.get("/me")
async def me_route(request: Request):
    return await get_user(request.state.user_id)