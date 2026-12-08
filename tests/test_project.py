"""Project 模型单元测试"""

import pytest

from project_manager.exceptions import InvalidDataError
from project_manager.models.project import Project


def test_create_project_defaults() -> None:
    """测试创建 Project 时的默认属性值与 ID 自增逻辑。"""
    p1 = Project("项目默认值测试", "测试创建项目时各类默认值是否正常")
    p2 = Project("第二个项目")

    assert p1.name == "项目默认值测试"
    assert p1.description == "测试创建项目时各类默认值是否正常"
    assert p1.status == "active"
    # 避免跨秒导致的偶发失败，仅校验时间戳已正确生成
    assert isinstance(p1.created_at, str) and p1.created_at
    assert isinstance(p1.updated_at, str) and p1.updated_at
    # 通过差值断言自增，避免受其他测试文件执行顺序影响
    assert p2.id == p1.id + 1


def test_update_status_to_completed() -> None:
    """测试项目状态正常流转。"""
    project = Project("状态流转测试")

    project.update_status("completed")
    assert project.status == "completed"

    project.update_status("archived")
    assert project.status == "archived"


def test_invalid_status_raises_error() -> None:
    """测试传入非法状态时，必须抛出 InvalidDataError。"""
    project = Project("测试非法状态值")

    with pytest.raises(InvalidDataError):
        project.update_status("非法测试字段")


def test_to_dict_and_from_dict() -> None:
    """测试 Project 序列化与反序列化后数据保持一致。"""
    original = Project(
        name="数据转换测试",
        description="序列化与反序列化测试",
        status="active",
    )

    data = original.to_dict()
    restored = Project.from_dict(data)

    assert restored.id == original.id
    assert restored.name == original.name
    assert restored.description == original.description
    assert restored.status == original.status
    assert restored.created_at == original.created_at
    assert restored.updated_at == original.updated_at
