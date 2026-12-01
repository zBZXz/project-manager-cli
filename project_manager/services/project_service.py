"""项目服务层"""

from project_manager.models.project import Project


def get_project_by_id(projects: list[Project], project_id: int) -> Project | None:
    """根据 ID 查找项目，若不存在返回 None。"""
    for project in projects:
        if project.id == project_id:
            return project
    return None


def filter_projects_by_status(projects: list[Project], status: str) -> list[Project]:
    """根据状态筛选项目列表。"""
    return [project for project in projects if project.status == status]
