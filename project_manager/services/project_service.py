"""项目服务层"""

from datetime import datetime

from project_manager.exceptions import ProjectNotFoundError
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


def update_project(
    projects: list[Project],
    project_id: int,
    name: str | None = None,
    description: str | None = None,
    status: str | None = None,
) -> Project:
    """更新指定 ID 的项目信息，找不到时抛出 ProjectNotFoundError。"""
    target = get_project_by_id(projects, project_id)
    if target is None:
        raise ProjectNotFoundError(project_id)

    # 使用 changed 标记记录是否有普通字段发生变更，避免每个 if 分支重复赋值 updated_at
    changed = False
    if name is not None:
        target.name = name
        changed = True
    if description is not None:
        target.description = description
        changed = True
    if status is not None:
        # update_status 内部已包含状态校验和 updated_at 刷新
        target.update_status(status)

    if changed:
        target.updated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    return target


def delete_project(projects: list[Project], project_id: int) -> Project:
    """根据 ID 删除项目，若不存在则抛出 ProjectNotFoundError。"""
    # 1. 先复用已有查询方法查找目标对象
    target = get_project_by_id(projects, project_id)
    if target is None:
        # 2. 找不到时主动抛出自定义业务异常，而不是静默忽略
        raise ProjectNotFoundError(project_id)

    # 3. 从列表中移除并返回被删除的项目对象
    projects.remove(target)
    return target
