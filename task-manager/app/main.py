# הקובץ הראשי של השרת
#
# כאן יוצרים את השרת, מחברים את כל הנתבים,
# מגדירים את הדלפק של השגיאות, מגישים את הלקוח ומפעילים את השומרים

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.database import get_connection
from app.core.exceptions import NotFoundError, NotAllowedError, AuthError
from app.routers.user_router import router as user_router
from app.routers.project_router import router as project_router
from app.routers.task_router import router as task_router
from app.routers.comment_router import router as comment_router
from app.routers.report_router import router as report_router
from app.middlewares.auth_middleware import auth_middleware
from app.middlewares.log_middleware import log_middleware

app = FastAPI()


# הדלפק של השגיאות: כל שגיאה שהטבח זורק הופכת כאן לתשובת JSON עם הקוד המתאים
# ככה לא צריך try ו except בכל נתב


# משהו לא נמצא
@app.exception_handler(NotFoundError)
async def not_found_handler(request, error):
    return JSONResponse(status_code=404, content={"detail": str(error)})


# אין הרשאה לפעולה
@app.exception_handler(NotAllowedError)
async def not_allowed_handler(request, error):
    return JSONResponse(status_code=403, content={"detail": str(error)})


# ההתחברות נכשלה
@app.exception_handler(AuthError)
async def auth_error_handler(request, error):
    return JSONResponse(status_code=401, content={"detail": str(error)})


# בקשה לא הגיונית
@app.exception_handler(ValueError)
async def value_error_handler(request, error):
    return JSONResponse(status_code=400, content={"detail": str(error)})


# מחברים את כל הנתבים לשרת
app.include_router(user_router)
app.include_router(project_router)
app.include_router(task_router)
app.include_router(comment_router)
app.include_router(report_router)

# הלקוח: כל הקבצים בתיקייה client מוגשים בכתובת client
app.mount("/client", StaticFiles(directory="client", html=True), name="client")

# השומרים: האחרון שנרשם רץ ראשון, לכן הלוג עוטף את האימות
app.middleware("http")(auth_middleware)
app.middleware("http")(log_middleware)


# דף הבית, לבדוק שהשרת עובד
@app.get("/")
async def home():
    return {"message": "שלום, השרת עובד!"}


# בדיקה שהחיבור למסד עובד
@app.get("/db-test")
async def db_test():
    conn = await get_connection()
    cursor = await conn.cursor()
    await cursor.execute("SELECT COUNT(*) FROM users")
    row = await cursor.fetchone()
    await cursor.close()
    await conn.close()
    return {"users_count": row[0]}