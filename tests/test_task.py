"""Task 模型单元测试示例"""

import pytest

from project_manager.exceptions import InvalidDataError
from project_manager.models.task import Task


def test_create_task_defaults() -> None:
    """测试创建 Task 时的默认属性值。"""
    task = Task(project_id=1, task_id=1, title="编写单元测试")

    assert task.project_id == 1
    assert task.task_id == 1
    assert task.title == "编写单元测试"
    assert task.priority == "medium"
    assert task.status == "todo"
    assert task.done_at is None


def test_update_status_to_done() -> None:
    """测试状态更新为 done 时自动记录完成时间，切回 todo 时清空。"""
    task = Task(project_id=1, task_id=2, title="学习 pytest")

    task.update_status("done")
    assert task.status == "done"
    assert task.done_at is not None

    task.update_status("todo")
    assert task.status == "todo"
    assert task.done_at is None


def test_invalid_status_raises_error() -> None:
    """测试传入非法状态时，必须抛出 InvalidDataError。"""
    task = Task(project_id=1, task_id=3, title="异常测试")

    with pytest.raises(InvalidDataError):
        task.update_status("unknown")


def test_to_dict_and_from_dict() -> None:
    """测试 Task 序列化与反序列化后数据保持一致。"""
    original = Task(
        project_id=2,
        task_id=10,
        title="整理笔记",
        priority="high",
        status="in_progress",
        description="第三周总结",
    )

    data = original.to_dict()
    restored = Task.from_dict(data)

    assert restored.project_id == original.project_id
    assert restored.task_id == original.task_id
    assert restored.title == original.title
    assert restored.priority == original.priority
    assert restored.status == original.status
    assert restored.description == original.description
