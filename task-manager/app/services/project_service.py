# הטבח של הפרויקטים
#
# כאן נמצאים החוקים של פרויקטים
# החוק היחיד: פרויקט שלא קיים מחזיר שגיאה

from app.core.exceptions import NotFoundError
from app.repositories.project_repository import create_project, get_all_projects, get_project_by_id


# יוצרת פרויקט חדש ומחזירה את המספר שלו
async def add_project(name, description, user_id):
    return await create_project(name, description, user_id)


# מחזירה את כל הפרויקטים
async def list_projects():
    return await get_all_projects()


# מחזירה פרויקט אחד, ואם הוא לא קיים זורקת שגיאה
async def get_project(project_id):
    project = await get_project_by_id(project_id)
    if project is None:
        raise NotFoundError("Project not found")
    return project