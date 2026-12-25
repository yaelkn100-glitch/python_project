# הרשאות: מי מותר לו לעשות מה
#
# כאן נמצאים דקורטורים שבודקים את התפקיד של המשתמש
# לפני שכתובת רצה
#
# admin_only מאפשר להיכנס רק למנהל
# developer_only מאפשר להיכנס רק למפתח
# משתמש אחר מקבל 403 והכתובת לא רצה
#
# התפקיד נלקח מהבקשה, אחרי שהשומר בכניסה רשם אותו
# לכן כל כתובת שמשתמשת בדקורטור חייבת לקבל request

from functools import wraps

from fastapi.responses import JSONResponse


# דקורטור שמאפשר להיכנס רק למנהל
def admin_only(func):
    # שומר על השם והפרמטרים של הכתובת המקורית כדי ש FastAPI יכיר אותם
    @wraps(func)
    # העטיפה שרצה במקום הכתובת
    async def wrapper(*args, **kwargs):
        # לוקחים את הבקשה מתוך הפרמטרים של הכתובת
        request = kwargs["request"]
        # אם התפקיד הוא לא מנהל מחזירים 403 והכתובת לא רצה
        if request.state.role != "admin":
            return JSONResponse(status_code=403, content={"detail": "Admins only"})
        # אם זה מנהל מריצים את הכתובת המקורית ומחזירים את התשובה שלה
        return await func(*args, **kwargs)
    # מחזירים את העטיפה כדי שהיא תחליף את הכתובת
    return wrapper


# דקורטור שמאפשר להיכנס רק למפתח
def developer_only(func):
    # שומר על השם והפרמטרים של הכתובת המקורית כדי ש FastAPI יכיר אותם
    @wraps(func)
    # העטיפה שרצה במקום הכתובת
    async def wrapper(*args, **kwargs):
        # לוקחים את הבקשה מתוך הפרמטרים של הכתובת
        request = kwargs["request"]
        # אם התפקיד הוא לא מפתח מחזירים 403 והכתובת לא רצה
        if request.state.role != "developer":
            return JSONResponse(status_code=403, content={"detail": "Developers only"})
        # אם זה מפתח מריצים את הכתובת המקורית ומחזירים את התשובה שלה
        return await func(*args, **kwargs)
    # מחזירים את העטיפה כדי שהיא תחליף את הכתובת
    return wrapper