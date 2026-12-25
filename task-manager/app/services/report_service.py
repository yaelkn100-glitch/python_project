# הטבח של הדוחות

# אוסף את כל המספרים מהמחסנאי לדוח אחד

from app.repositories.report_repository import (
    count_tasks_by_status, average_close_minutes, count_tasks_by_developer
)


# בונה את הדוח המלא
async def get_report():
    # מתחילים מאפס בכל סטטוס, כדי שגם סטטוס בלי משימות יופיע
    by_status = {"open": 0, "in_progress": 0, "done": 0, "closed": 0}
    # מעדכנים במספרים האמיתיים מהמסד
    by_status.update(await count_tasks_by_status())

    minutes = await average_close_minutes()
    # הופכים לשעות עם שתי ספרות אחרי הנקודה, ואם אין משימות סגורות נשאר ריק
    hours = round(minutes / 60, 2) if minutes is not None else None

    return {
        "tasks_by_status": by_status,
        "average_close_hours": hours,
        "tasks_by_developer": await count_tasks_by_developer(),
    }