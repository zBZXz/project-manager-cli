"""JSON 持久化模块（json_storage）单元测试"""

from pathlib import Path

from project_manager.models.project import Project
from project_manager.models.task import Task
from project_manager.storage.json_storage import load_data, save_data


def test_save_and_load_data(tmp_path: Path) -> None:
    """测试正常保存与读取包含中文的数据。"""
    file_path = tmp_path / "data.json"
    payload = [{"id": 1, "name": "测试项目", "tags": ["Python", "CLI"]}]

    save_data(str(file_path), payload)
    loaded = load_data(str(file_path))

    assert loaded == payload


def test_save_data_creates_nested_directory(tmp_path: Path) -> None:
    """测试目标父目录不存在时，save_data 会自动创建目录。"""
    nested_file = tmp_path / "nested" / "sub" / "items.json"

    save_data(str(nested_file), {"ok": True})

    assert nested_file.exists()
    assert load_data(str(nested_file)) == {"ok": True}


def test_load_data_file_not_found_returns_empty_list(tmp_path: Path) -> None:
    """测试读取不存在的文件时，安全返回空列表。"""
    missing_file = tmp_path / "does_not_exist.json"

    assert load_data(str(missing_file)) == []


def test_load_data_corrupted_json_returns_empty_list(tmp_path: Path) -> None:
    """测试文件为空或 JSON 格式损坏时，安全返回空列表。"""
    corrupted_file = tmp_path / "broken.json"
    corrupted_file.write_text("{broken json...", encoding="utf-8")

    assert load_data(str(corrupted_file)) == []

    empty_file = tmp_path / "empty.json"
    empty_file.write_text("", encoding="utf-8")

    assert load_data(str(empty_file)) == []


def test_models_roundtrip_via_json_storage(tmp_path: Path) -> None:
    """测试 Project 与 Task 对象通过 json_storage 完整持久化与恢复。"""
    project_file = tmp_path / "project.json"
    task_file = tmp_path / "task.json"

    p = Project("持久化测试项目", "验证对象恢复")
    t = Task(p.id, task_id=101, title="验证任务恢复", priority="high", status="in_progress")

    save_data(str(project_file), [p.to_dict()])
    save_data(str(task_file), [t.to_dict()])

    restored_projects = [Project.from_dict(d) for d in load_data(str(project_file))]
    restored_tasks = [Task.from_dict(d) for d in load_data(str(task_file))]

    assert len(restored_projects) == 1
    assert restored_projects[0].id == p.id
    assert restored_projects[0].name == p.name

    assert len(restored_tasks) == 1
    assert restored_tasks[0].task_id == t.task_id
    assert restored_tasks[0].title == t.title
    assert restored_tasks[0].priority == "high"
