# הטפסים של משתמשים

# UserCreate מה שולחים כדי ליצור משתמש חדש
# UserLogin מה שולחים כדי להתחבר
# UserUpdate מה שולחים כדי לערוך משתמש קיים

# pydantic בודק את הטופס לבד כשהוא מגיע לשרת
# אם משהו חסר או לא תקין, למשל סיסמה קצרה או תפקיד לא קיים,
# הבקשה נעצרת עם 422 עוד לפני שהיא מגיעה לנתב

import re
from pydantic import BaseModel, Field, field_validator


# טופס ליצירת משתמש חדש
class UserCreate(BaseModel):
    # שם משתמש, חובה, עד 50 תווים כמו בטבלה
    username: str = Field(..., min_length=1, max_length=50)
    # סיסמה, לפחות 8 תווים, ולא יותר מ 72 כי זה הגבול של bcrypt
    password: str = Field(..., min_length=8, max_length=72)
    # שם מלא, חובה, עד 100 תווים
    full_name: str = Field(..., min_length=1, max_length=100)
    # תפקיד, חובה
    role: str = Field(...)

    # בודקים שהתפקיד הוא אחד משלושת התפקידים
    @field_validator("role")
    @classmethod
    def validate_role(cls, role):
        if role not in ("admin", "developer", "viewer"):
            raise ValueError("Role must be one of: admin, developer, viewer")
        return role

    # בודקים ששם המשתמש מכיל רק אותיות באנגלית, ספרות וקו תחתון, בעזרת ביטוי רגולרי
    @field_validator("username")
    @classmethod
    def validate_username(cls, username):
        if not re.fullmatch(r"[A-Za-z0-9_]+", username):
            raise ValueError("Username can contain only English letters, digits and underscore")
        return username

# טופס להתחברות
class UserLogin(BaseModel):
    # שם משתמש
    username: str = Field(..., min_length=1, max_length=50)
    # סיסמה
    password: str = Field(..., min_length=8, max_length=72)


# טופס לעריכת משתמש, מותר לשנות רק שם מלא ותפקיד
class UserUpdate(BaseModel):
    # שם מלא, חובה, עד 100 תווים
    full_name: str = Field(..., min_length=1, max_length=100)
    # תפקיד, חובה
    role: str = Field(...)

    # בודקים שהתפקיד הוא אחד משלושת התפקידים
    @field_validator("role")
    @classmethod
    def validate_role(cls, role):
        if role not in ("admin", "developer", "viewer"):
            raise ValueError("Role must be one of: admin, developer, viewer")
        return role