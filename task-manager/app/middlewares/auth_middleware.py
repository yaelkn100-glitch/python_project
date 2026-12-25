# השומר בכניסה
#
# כל בקשה לשרת עוברת כאן קודם, ונבדק שיש טוקן תקין ב cookie
# אם אין טוקן, או שהוא מזויף או פג תוקף, מחזירים 401 והבקשה נעצרת
# אם הטוקן תקין, רושמים על הבקשה מי המשתמש ומה התפקיד שלו, ונותנים לעבור
#
# יש כתובות פתוחות שלא צריך בשבילן טוקן, כמו התחברות והתנתקות
# וגם כל הקבצים של הלקוח, כי צריך לראות את מסך ההתחברות לפני שמתחברים

from fastapi import Request
from fastapi.responses import JSONResponse

from app.core.security import verify_token

# הכתובות שמותר להיכנס אליהן בלי טוקן
PUBLIC_PATHS = {"/", "/login", "/logout", "/docs", "/openapi.json"}


# השומר: רץ לפני כל בקשה ובודק שיש טוקן תקין
async def auth_middleware(request: Request, call_next):
    # שלב 1: כתובת פתוחה או קובץ של הלקוח, נותנים לעבור בלי לבדוק טוקן
    if request.url.path in PUBLIC_PATHS or request.url.path.startswith("/client"):
        response = await call_next(request)
        return response
    # שלב 2: לוקחים את הטוקן מתוך ה cookie, ואם אין טוקן מחזירים 401
    token = request.cookies.get("Authorization")
    if token is None:
        return JSONResponse(status_code=401, content={"detail": "Please login"})
    # שלב 3: בודקים שהטוקן אמיתי ולא פג תוקף, ואם לא מחזירים 401
    payload = verify_token(token)
    if payload is None:
        return JSONResponse(status_code=401, content={"detail": "Please login"})
    # שלב 4: רושמים על הבקשה את מספר המשתמש ואת התפקיד שלו
    request.state.user_id = int(payload["sub"])
    request.state.role = payload["role"]
    # שלב 5: הכול תקין, מעבירים את הבקשה הלאה ומחזירים את התשובה
    response = await call_next(request)
    return response