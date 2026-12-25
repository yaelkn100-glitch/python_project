# הנתב של הדוחות

# כל משתמש מחובר יכול לראות את הדוחות, כמו שכתוב בדרישות

from fastapi import APIRouter

from app.services.report_service import get_report

router = APIRouter()


# הדוח המלא על כל המשימות
@router.get("/reports")
async def get_report_route():
    return await get_report()