# טפסים של משימות

# TaskBase השדות שמשותפים ליצירה ולעריכה
# TaskCreate מה שולחים כדי ליצור משימה, כולל לאיזה פרויקט היא שייכת
# TaskUpdate מה שולחים כדי לערוך משימה קיימת

# את הסטטוס לא שולחים בטופס, הוא משתנה רק דרך הפעולות
# לקיחה, סיום ואישור

from datetime import datetime
from pydantic import BaseModel, Field, field_validator


# השדות שמשותפים לשני הטפסים
class TaskBase(BaseModel):
    # כותרת המשימה, חובה, עד 150 תווים כמו בטבלה
    title: str = Field(..., min_length=1, max_length=150)
    # תיאור, לא חובה
    description: str | None = Field(None, max_length=1000)
    # עדיפות, אם לא שולחים אז בינונית
    priority: str = Field("medium")
    # תאריך יעד, לא חובה
    due_date: datetime | None = None

    # בודקים שהעדיפות היא אחת משלוש האפשרויות
    @field_validator("priority")
    @classmethod
    def validate_priority(cls, priority):
        if priority not in ("low", "medium", "high"):
            raise ValueError("Priority must be one of: low, medium, high")
        return priority


# טופס ליצירת משימה, יורש את כל השדות ומוסיף פרויקט
class TaskCreate(TaskBase):
    # לאיזה פרויקט המשימה שייכת, מספר חיובי
    project_id: int = Field(..., ge=1)


# טופס לעריכת משימה, אותם שדות בדיוק
class TaskUpdate(TaskBase):
    pass