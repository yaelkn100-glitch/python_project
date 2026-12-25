# כלי אבטחה: יצירה ובדיקה של טוקנים (JWT).
#
# - create_token: יוצרת טוקן חדש עם פרטי המשתמש ותאריך תפוגה.
#   משתמשים בה בהתחברות (user_service).
# - verify_token: בודקת שטוקן תקין ושלא פג תוקפו, ומחזירה את התוכן שלו.
#   משתמשים בה ב-middleware, בכל בקשה מוגנת.

import jwt
from datetime import datetime,timedelta,timezone

SECRET_KEY = "k8Fz2pQx9LmW4tRv7NcY1sHd6JbE3uGa"
ALGORITHM = "HS256"

# יוצרת טוקן (JWT) חדש.
# מקבלת מילון עם פרטי המשתמש (sub = ה-id, role = התפקיד),
# מוסיפה תאריך תפוגה (exp) של 30 דקות מעכשיו,
# וחותמת על הכול עם SECRET_KEY. מחזירה את הטוקן כמחרוזת.
def create_token(data:dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc)+timedelta(minutes=30)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


# בודקת טוקן שהגיע בבקשה.
# אם הוא תקין ולא פג תוקפו - מחזירה את התוכן שלו (sub, role, exp).
# אם פג תוקפו (ExpiredSignatureError) - מחזירה None.
# אם הוא מזויף, שונה או שבור (InvalidTokenError) - מחזירה None.
def verify_token(token: str):
    try:
        payload=jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None