# הנתב של הפרויקטים
#
# מקבל בקשות, שולח אותן לטבח ומחזיר תשובה
# שגיאות מהטבח עוברות לבד לדלפק שב main

from fastapi import APIRouter, Request

from app.core.permissions import admin_only
from app.schemas.project_schema import ProjectCreate
from app.services.project_service import add_project, list_projects, get_project

router = APIRouter()


# מנהל יוצר פרויקט חדש
@router.post("/projects", status_code=201)
@admin_only
async def create_project_route(project: ProjectCreate, request: Request):
    project_id = await add_project(project.name, project.description, request.state.user_id)
    return {"id": project_id}


# כל הפרויקטים
@router.get("/projects")
async def get_projects_route():
    return await list_projects()


# פרויקט אחד לפי המספר שלו, ואם הוא לא קיים הדלפק מחזיר 404
@router.get("/projects/{project_id}")
async def get_project_route(project_id: int):
    return await get_project(project_id)