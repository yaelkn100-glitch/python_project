# בדיקות של המשימות: יצירה, עדכון וסינון

# כדי לא לגעת במסד האמיתי מחליפים את המחסנאי בפונקציות מזויפות
# בעזרת monkeypatch, ככה בודקים רק את החוקים של הטבח

import asyncio

import pytest
from pydantic import ValidationError

from app.core.exceptions import NotFoundError
from app.schemas.task_schema import TaskCreate
from app.services import task_service


# רשימת משימות מומצאת לבדיקות הסינון
FAKE_TASKS = [
    {"id": 1, "title": "Build home page", "status": "closed", "priority": "high", "assigned_to": 3},
    {"id": 2, "title": "Add shopping cart", "status": "open", "priority": "high", "assigned_to": None},
    {"id": 3, "title": "Fix login bug", "status": "open", "priority": "low", "assigned_to": None},
    {"id": 4, "title": "Payment page", "status": "in_progress", "priority": "high", "assigned_to": 3},
]


# ---------- יצירת משימה ----------

# טופס תקין, ועדיפות שלא שלחו מקבלת medium לבד
def test_task_form_default_priority():
    task = TaskCreate(title="New task", project_id=1)
    assert task.priority == "medium"


# עדיפות לא חוקית נפסלת בטופס
def test_task_form_bad_priority():
    with pytest.raises(ValidationError):
        TaskCreate(title="New task", priority="urgent", project_id=1)


# יצירת משימה בפרויקט שלא קיים זורקת NotFoundError
def test_add_task_project_not_found(monkeypatch):
    async def fake_get_project(project_id):
        return None
    monkeypatch.setattr(task_service, "get_project_by_id", fake_get_project)

    with pytest.raises(NotFoundError):
        asyncio.run(task_service.add_task("New task", None, "low", None, 99, 1))


# יצירת משימה בפרויקט קיים מחזירה את המספר של המשימה החדשה
def test_add_task_success(monkeypatch):
    async def fake_get_project(project_id):
        return {"id": project_id}

    async def fake_create_task(title, description, priority, due_date, project_id, created_by):
        return 7
    monkeypatch.setattr(task_service, "get_project_by_id", fake_get_project)
    monkeypatch.setattr(task_service, "create_task", fake_create_task)

    assert asyncio.run(task_service.add_task("New task", None, "low", None, 1, 1)) == 7


#  עדכון משימה

# משימה סגורה אי אפשר לערוך
def test_edit_closed_task(monkeypatch):
    async def fake_get_task(task_id):
        return {"id": task_id, "status": "closed"}
    monkeypatch.setattr(task_service, "get_task_by_id", fake_get_task)

    with pytest.raises(ValueError):
        asyncio.run(task_service.edit_task(1, "New title", None, "low", None))


# משימה פתוחה כן אפשר לערוך, ובודקים שהמחסנאי באמת נקרא
def test_edit_open_task(monkeypatch):
    calls = []

    async def fake_get_task(task_id):
        return {"id": task_id, "status": "open"}

    async def fake_update(task_id, title, description, priority, due_date):
        calls.append(title)
    monkeypatch.setattr(task_service, "get_task_by_id", fake_get_task)
    monkeypatch.setattr(task_service, "update_task_details", fake_update)

    asyncio.run(task_service.edit_task(2, "New title", None, "low", None))
    assert calls == ["New title"]


#  סינון

# כל סינון מחזיר את המשימות הנכונות
@pytest.mark.parametrize("filters, expected_ids", [
    ({}, [1, 2, 3, 4]),
    ({"status": "open"}, [2, 3]),
    ({"priority": "high"}, [1, 2, 4]),
    ({"assigned_to": 3}, [1, 4]),
    ({"text": "PAGE"}, [1, 4]),
    ({"status": "open", "priority": "high"}, [2]),
])
def test_filter_tasks(filters, expected_ids):
    result = task_service.filter_tasks(FAKE_TASKS, **filters)
    assert [t["id"] for t in result] == expected_ids