# השגיאות שלנו
#
# כל סוג שגיאה אומר לשרת איזה קוד להחזיר
# NotFoundError משהו לא קיים, מחזירים 404
# NotAllowedError אין הרשאה לפעולה, מחזירים 403
# AuthError שם או סיסמה שגויים בהתחברות, מחזירים 401
# בקשה לא הגיונית נשארת ValueError, מחזירים 400
#
# את ההפיכה לקוד עושים ה exception handlers שב main


# שגיאה כשמשהו לא נמצא במסד
class NotFoundError(Exception):
    pass


# שגיאה כשלמשתמש אסור לעשות את הפעולה
class NotAllowedError(Exception):
    pass


# שגיאה כשההתחברות נכשלה
class AuthError(Exception):
    pass