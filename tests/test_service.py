"""服务层（project_service / task_service）单元测试"""

import pytest

from project_manager.exceptions import (
    InvalidDataError,
    ProjectNotFoundError,
    TaskNotFoundError,
)
from project_manager.models.project import Project
from project_manager.models.task import Task
from project_manager.services.project_service import (
    delete_project,
    filter_projects_by_status,
    get_project_by_id,
    update_project,
)
from project_manager.services.task_service import (
    delete_task,
    get_high_priority_tasks,
    get_task_by_task_id,
    get_tasks_by_project_id,
    get_tasks_by_status,
    update_task,
)


@pytest.fixture
def sample_projects() -> list[Project]:
    """提供一组隔离的测试用项目列表。"""
    return [
        Project("项目A", "进行中的项目", status="active"),
        Project("项目B", "已完成的项目", status="completed"),
        Project("项目C", "另一个进行中项目", status="active"),
    ]


@pytest.fixture
def sample_tasks(sample_projects: list[Project]) -> list[Task]:
    """提供一组隔离的测试用任务列表。"""
    p1_id = sample_projects[0].id
    p2_id = sample_projects[1].id
    return [
        Task(p1_id, task_id=1, title="高优待办", priority="high", status="todo"),
        Task(p1_id, task_id=2, title="高优已完成", priority="high", status="done"),
        Task(p1_id, task_id=3, title="中优进行中", priority="medium", status="in_progress"),
        Task(p2_id, task_id=4, title="高优进行中", priority="high", status="in_progress"),
    ]


# ==================== project_service 测试 ====================


def test_get_project_by_id_found_and_not_found(sample_projects: list[Project]) -> None:
    """测试根据 ID 查找项目（存在与不存在两种情况）。"""
    target = sample_projects[0]
    assert get_project_by_id(sample_projects, target.id) is target
    assert get_project_by_id(sample_projects, 99999) is None


def test_filter_projects_by_status(sample_projects: list[Project]) -> None:
    """测试按状态筛选项目列表。"""
    active_list = filter_projects_by_status(sample_projects, "active")
    assert len(active_list) == 2
    assert all(p.status == "active" for p in active_list)

    archived_list = filter_projects_by_status(sample_projects, "archived")
    assert archived_list == []


def test_update_project_success(sample_projects: list[Project]) -> None:
    """测试正常更新项目名称、描述与状态。"""
    target_id = sample_projects[0].id
    updated = update_project(
        sample_projects,
        target_id,
        name="项目A-新版",
        description="更新后的描述",
        status="completed",
    )

    assert updated.name == "项目A-新版"
    assert updated.description == "更新后的描述"
    assert updated.status == "completed"


def test_update_project_not_found_raises(sample_projects: list[Project]) -> None:
    """测试更新不存在的项目时抛出 ProjectNotFoundError。"""
    with pytest.raises(ProjectNotFoundError):
        update_project(sample_projects, 99999, name="不存在")


def test_update_project_invalid_status_raises(sample_projects: list[Project]) -> None:
    """测试更新项目为非法状态时抛出 InvalidDataError。"""
    target_id = sample_projects[0].id
    with pytest.raises(InvalidDataError):
        update_project(sample_projects, target_id, status="invalid_status")


def test_delete_project_success_and_not_found(sample_projects: list[Project]) -> None:
    """测试删除项目成功及不存在时抛出 ProjectNotFoundError。"""
    target = sample_projects[1]
    deleted = delete_project(sample_projects, target.id)

    assert deleted is target
    assert len(sample_projects) == 2
    assert get_project_by_id(sample_projects, target.id) is None

    with pytest.raises(ProjectNotFoundError):
        delete_project(sample_projects, target.id)


# ==================== task_service 测试 ====================


def test_get_task_by_task_id(sample_tasks: list[Task]) -> None:
    """测试根据任务 ID 查找任务。"""
    assert get_task_by_task_id(sample_tasks, 1) is sample_tasks[0]
    assert get_task_by_task_id(sample_tasks, 99999) is None


def test_get_tasks_by_project_id(
    sample_projects: list[Project], sample_tasks: list[Task]
) -> None:
    """测试获取指定项目下的所有任务。"""
    p1_id = sample_projects[0].id
    p1_tasks = get_tasks_by_project_id(sample_tasks, p1_id)

    assert len(p1_tasks) == 3
    assert all(t.project_id == p1_id for t in p1_tasks)
    assert get_tasks_by_project_id(sample_tasks, 99999) == []


def test_get_tasks_by_status(sample_tasks: list[Task]) -> None:
    """测试按状态筛选任务。"""
    in_progress = get_tasks_by_status(sample_tasks, "in_progress")
    assert len(in_progress) == 2
    assert {t.task_id for t in in_progress} == {3, 4}


def test_get_high_priority_tasks_excludes_done(sample_tasks: list[Task]) -> None:
    """测试高优先级未完成任务查询会排除已完成（done）的任务。"""
    urgent = get_high_priority_tasks(sample_tasks)
    assert {t.task_id for t in urgent} == {1, 4}


def test_update_task_success(sample_projects: list[Project], sample_tasks: list[Task]) -> None:
    """测试正常更新任务属性及状态联动 done_at。"""
    new_project_id = sample_projects[2].id
    updated = update_task(
        sample_tasks,
        task_id=1,
        title="高优待办-已调整",
        priority="low",
        status="done",
        description="补充描述",
        project_id=new_project_id,
    )

    assert updated.title == "高优待办-已调整"
    assert updated.priority == "low"
    assert updated.status == "done"
    assert updated.done_at is not None
    assert updated.description == "补充描述"
    assert updated.project_id == new_project_id


def test_update_task_errors(sample_tasks: list[Task]) -> None:
    """测试更新任务时的不存在与非法数据异常。"""
    with pytest.raises(TaskNotFoundError):
        update_task(sample_tasks, task_id=99999, title="不存在")

    with pytest.raises(InvalidDataError):
        update_task(sample_tasks, task_id=1, priority="urgent")

    with pytest.raises(InvalidDataError):
        update_task(sample_tasks, task_id=1, status="cancelled")


def test_delete_task_success_and_not_found(sample_tasks: list[Task]) -> None:
    """测试删除任务成功及不存在时抛出 TaskNotFoundError。"""
    deleted = delete_task(sample_tasks, 3)

    assert deleted.task_id == 3
    assert len(sample_tasks) == 3
    assert get_task_by_task_id(sample_tasks, 3) is None

    with pytest.raises(TaskNotFoundError):
        delete_task(sample_tasks, 3)
