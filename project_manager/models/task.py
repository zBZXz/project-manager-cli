"""任务数据模型

使用 Task 类表示一个任务，包含以下属性：
- project_id: int  所属项目 ID
- task_id: int     任务唯一标识
- title: str       任务标题
- priority: str    优先级（high / medium / low）
- status: str      状态（todo / in_progress / done）
- description: str 任务描述
- created_at: str  创建时间
- done_at: str     完成时间
"""

from project_manager.exceptions import InvalidDataError
from datetime import datetime

# 合法的任务状态与优先级常量
VALID_TASK_STATUSES = ("todo", "in_progress", "done")
VALID_TASK_PRIORITIES = ("high", "medium", "low")


class Task:
    """任务模型类，封装任务的属性与状态流转逻辑。"""

    def __init__(
        self,
        project_id: int,
        task_id: int,
        title: str,
        priority: str = "medium",
        status: str = "todo",
        description: str | None = None,
        created_at: str | None = None,
        done_at: str | None = None,
    ) -> None:
        """初始化 Task 实例。"""
        # 卫语句：构造时即校验合法性，防止产生非法状态的对象
        if priority not in VALID_TASK_PRIORITIES:
            raise InvalidDataError(
                f"Task.__init__: 优先级 '{priority}' 不合法，合法值为: {VALID_TASK_PRIORITIES}"
            )
        if status not in VALID_TASK_STATUSES:
            raise InvalidDataError(
                f"Task.__init__: 状态 '{status}' 不合法，合法值为: {VALID_TASK_STATUSES}"
            )

        # 必须先调用 datetime.now() 获取当前时间对象，再用小写 %d 表示日期
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        self.project_id = project_id
        self.task_id = task_id
        self.title = title
        self.priority = priority
        self.status = status
        self.description = description
        self.created_at = created_at or now
        # 若未显式传入 done_at，仅当初始状态为 done 时自动记录完成时间
        self.done_at = done_at or (now if status == "done" else None)

    def update_status(self, new_status: str) -> None:
        """更新任务状态，并自动联动更新 done_at 完成时间。"""
        # 卫语句：先拦截非法状态
        if new_status not in VALID_TASK_STATUSES:
            raise InvalidDataError(
                f"Task.update_status: 目标任务状态 '{new_status}' 不合法，合法状态为: {VALID_TASK_STATUSES}"
            )

        # 核心业务逻辑：直接修改当前实例(self)的属性
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.status = new_status
        self.done_at = now if new_status == "done" else None

    def to_dict(self) -> dict:
        """将 Task 实例序列化为普通字典，用于 JSON 保存。"""
        return {
            "project_id": self.project_id,
            "task_id": self.task_id,
            "title": self.title,
            "priority": self.priority,
            "status": self.status,
            "description": self.description,
            "created_at": self.created_at,
            "done_at": self.done_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        """从 JSON 读取的字典反序列化为 Task 实例。

        注意：返回值类型标注使用字符串 "Task"（前向引用），
        因为在类定义尚未结束时，Python 还无法直接解析 Task 这个类名。
        """
        # 使用 data.get() 读取可选字段，避免旧数据缺字段时触发 KeyError
        return cls(
            project_id=data["project_id"],
            task_id=data["task_id"],
            title=data["title"],
            priority=data["priority"],
            status=data["status"],
            description=data["description"],
            created_at=data["created_at"],
            done_at=data["done_at"],
        )

    def display_info(self) -> None:
        """格式化打印任务信息。"""
        done_str = self.done_at or "（未完成）"
        print(f"[任务 #{self.task_id}] {self.title}")
        print(f"  所属项目: #{self.project_id}")
        print(f"  优先级:   {self.priority}")
        print(f"  状态:     {self.status}")
        print(f"  创建时间: {self.created_at}")
        print(f"  完成时间: {done_str}")
