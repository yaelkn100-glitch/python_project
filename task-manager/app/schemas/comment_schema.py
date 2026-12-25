# הטופס של תגובה

# CommentCreate מה שולחים כדי לכתוב תגובה על משימה
# את מספר המשימה ואת הכותב לא שולחים בטופס
# המשימה מגיעה מהכתובת והכותב מגיע מהטוקן

from pydantic import BaseModel, Field


# טופס לתגובה חדשה
class CommentCreate(BaseModel):
    # תוכן התגובה, חובה, עד 1000 תווים כמו בטבלה
    content: str = Field(..., min_length=1, max_length=1000)