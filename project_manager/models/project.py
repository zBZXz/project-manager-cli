"""项目数据模型

使用 Project 类表示一个项目，包含以下属性：
- id: int          唯一标识
- name: str        项目名称
- description: str 项目描述
- status: str      状态（active / completed / archived）
- created_at: str  创建时间
- updated_at: str  最后更新时间
"""

from datetime import datetime

from project_manager.exceptions import InvalidDataError

# 合法的项目状态常量
VALID_PROJECT_STATUSES = ("active", "completed", "archived")


class Project:
    """项目模型类，封装项目的属性和状态流转逻辑。"""

    # 类属性：用于记录下一个可用的自增 ID（替代原来的模块级变量，封装在类内）
    _next_id: int = 1

    def __init__(
        self,
        name: str,
        description: str = "",
        status: str = "active",
        created_at: str | None = None,
        updated_at: str | None = None,
        id: int | None = None,
    ) -> None:
        """初始化 Project 实例。

        注意：id 默认为 None 而不是直接写 id=_next_id，
        因为 Python 的函数默认参数只在定义时求值一次，会导致所有实例拿到同一个 ID。
        """
        # 卫语句：构造时即校验状态合法性
        if status not in VALID_PROJECT_STATUSES:
            raise InvalidDataError(
                f"Project.__init__: 项目状态 '{status}' 不合法，合法状态为: {VALID_PROJECT_STATUSES}"
            )

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if id is None:
            self.id = Project._next_id
            Project._next_id += 1
        else:
            self.id = id
            # 若从 JSON 加载了更大的 ID，同步推进 _next_id，防止后续新建项目 ID 冲突
            if id >= Project._next_id:
                Project._next_id = id + 1

        self.name = name
        self.description = description
        self.status = status
        self.created_at = created_at or now
        self.updated_at = updated_at or now

    def update_status(self, new_status: str) -> None:
        """更新项目状态，并自动刷新 updated_at 更新时间。"""
        if new_status not in VALID_PROJECT_STATUSES:
            raise InvalidDataError(
                f"Project.update_status: 目标项目状态 '{new_status}' 不合法，合法状态为: {VALID_PROJECT_STATUSES}"
            )

        self.status = new_status
        self.updated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def to_dict(self) -> dict:
        """将 Project 实例序列化为 dict 格式，用于 JSON 存储。"""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "status": self.status,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Project":
        """从 JSON 读取的字典反序列化为 Project 实例。

        注意：返回值类型标注使用字符串 "Project"（前向引用），
        因为在类定义尚未结束时，Python 还无法直接解析 Project 这个类名。
        """
        # 使用 data.get() 读取可选字段，避免旧数据缺字段时触发 KeyError
        return cls(
            id=data.get("id"),
            name=data["name"],
            description=data.get("description", ""),
            status=data.get("status", "active"),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at"),
        )

    def display_info(self) -> None:
        """格式化打印项目信息。"""
        print(f"[项目 #{self.id}] {self.name}")
        print(f"  描述:     {self.description or '（无）'}")
        print(f"  状态:     {self.status}")
        print(f"  创建时间: {self.created_at}")
        print(f"  更新时间: {self.updated_at}")
