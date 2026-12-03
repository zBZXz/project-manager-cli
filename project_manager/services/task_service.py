"""任务服务层"""

from project_manager.exceptions import InvalidDataError, TaskNotFoundError
from project_manager.models.task import VALID_TASK_PRIORITIES, Task


def get_task_by_task_id(tasks: list[Task], task_id: int) -> Task | None:
    """根据任务 ID 查找任务，若不存在返回 None。"""
    for task in tasks:
        if task.task_id == task_id:
            return task
    return None


def get_tasks_by_project_id(tasks: list[Task], project_id: int) -> list[Task]:
    """获取指定项目下的所有任务。"""
    return [task for task in tasks if task.project_id == project_id]


def get_tasks_by_status(tasks: list[Task], status: str) -> list[Task]:
    """根据状态筛选任务。"""
    return [task for task in tasks if task.status == status]


def get_high_priority_tasks(tasks: list[Task]) -> list[Task]:
    """获取所有高优先级且尚未完成的任务。"""
    return [
        task
        for task in tasks
        if task.priority == "high" and task.status != "done"
    ]


def update_task(
    tasks: list[Task],
    task_id: int,
    title: str | None = None,
    priority: str | None = None,
    status: str | None = None,
    description: str | None = None,
    project_id: int | None = None,
) -> Task:
    """更新指定 ID 的任务信息，找不到时抛出 TaskNotFoundError。"""
    target = get_task_by_task_id(tasks, task_id)
    if target is None:
        raise TaskNotFoundError(task_id)

    # 卫语句：若传入了优先级，先校验其合法性
    if priority is not None:
        if priority not in VALID_TASK_PRIORITIES:
            raise InvalidDataError(
                f"update_task: 优先级 '{priority}' 不合法，合法值为: {VALID_TASK_PRIORITIES}"
            )
        target.priority = priority

    # 对象属性通过点号(.)直接赋值，不能使用字典下标(["..."])
    if project_id is not None:
        target.project_id = project_id
    if title is not None:
        target.title = title
    if description is not None:
        target.description = description
    if status is not None:
        # update_status 内部会自动校验状态合法性并联动更新 done_at
        target.update_status(status)

    return target


def delete_task(tasks: list[Task], task_id: int) -> Task:
    """根据 ID 删除任务，若不存在则抛出 TaskNotFoundError。"""
    target = get_task_by_task_id(tasks, task_id)
    if target is None:
        raise TaskNotFoundError(task_id)

    tasks.remove(target)
    return target
