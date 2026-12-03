"""自定义业务异常模块"""


class ProjectManagerError(Exception):
    """项目管理系统的基础异常类（所有自定义异常的父类）。"""


class ProjectNotFoundError(ProjectManagerError):
    """当查找或操作的项目 ID 不存在时抛出。"""

    def __init__(self, project_id: int) -> None:
        self.project_id = project_id
        message = f"项目 #{project_id} 不存在"
        super().__init__(message)

class TaskNotFoundError(ProjectManagerError):
    """当查找或操作的任务 ID 不存在时抛出。"""

    def __init__(self, task_id: int) -> None:
        self.task_id = task_id
        message = f"任务 #{task_id} 不存在"
        super().__init__(message)

class InvalidDataError(ProjectManagerError):
    pass
