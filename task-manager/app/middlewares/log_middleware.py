# שומר הלוג: היומן של השרת
#
# אחרי כל בקשה הוא כותב שורה לקובץ app.log
# בשורה יש: זמן, משתמש, נתיב וסטטוס
#
# הוא לא עוצר אף בקשה, רק רושם מה קרה
# אם המשתמש לא מחובר, נכתב guest במקום המספר שלו
from http.client import responses

from fastapi import Request,Response
from datetime import datetime

# הפקידה עם המחברת: רושמת כל בקשה שעברה בשרת
async def log_middleware(request: Request, call_next):
    # שלב 1 נותנים לבקשה לעבור פנימה ומחכים לתשובה
    response = await call_next(request)
    # שלב 2 בודקים מי המשתמש ואם אין אז guest
    user = getattr(request.state, "user_id", "guest")
    # שלב 3 לוקחים את השעה של עכשיו
    time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    # שלב 4 בונים את השורה ליומן
    line = f"{time} | user: {user} | {request.method} {request.url.path} | status: {response.status_code}\n"
    # שלב 5 כותבים את השורה לסוף הקובץ
    with open("app.log", "a", encoding="utf-8") as file:
        file.write(line)
    # שלב 6 מחזירים את התשובה
    return response

