# טפסים של פרויקטים
# ProjectCreate מגדיר מה שולחים כדי ליצור פרויקט חדש
# שם הפרויקט חובה והתיאור לא חובה
# את מי שיצר את הפרויקט השרת לוקח לבד מהטוקן

from pydantic import BaseModel, Field


# הפרטים שהמנהל ממלא כשהוא יוצר פרויקט
class ProjectCreate(BaseModel):
    # שם הפרויקט, חובה, עד 100 תווים כמו בטבלה
    name: str = Field(..., min_length=1, max_length=100)
    # תיאור הפרויקט, לא חובה, עד 500 תווים כמו בטבלה
    description: str | None = Field(None, max_length=500)