"""AI 项目管理与任务记录系统 - 主入口"""

from pathlib import Path

from project_manager.exceptions import InvalidDataError
from project_manager.models.project import Project
from project_manager.models.task import Task
from project_manager.services.project_service import (
    filter_projects_by_status,
    get_project_by_id,
)
from project_manager.services.task_service import (
    get_high_priority_tasks,
    get_tasks_by_project_id,
)
from project_manager.storage.json_storage import load_data, save_data

# 使用相对当前文件的动态路径定位 data 目录，避免硬编码绝对路径
DATA_DIR = Path(__file__).resolve().parent / "data"


def main() -> None:
    print("=" * 45)
    print("   AI 项目管理与任务记录系统")
    print("=" * 45)
    print()

    # 1. 创建示例项目（使用 Project 类实例化）
    p1 = Project("Python 学习计划", "11月系统学习 Python 基础")
    p2 = Project("个人博客")
    p3 = Project("CLI 工具开发", "开发一个命令行项目管理工具")
    projects = [p1, p2, p3]

    print(f"【项目列表】共有 {len(projects)} 个项目：\n")
    for project in projects:
        project.display_info()
        print()

    # 2. 创建示例任务（使用 Task 类实例化）
    t1 = Task(p1.id, 1, "学习 Python 基础知识", priority="medium", status="todo")
    t2 = Task(p1.id, 2, "整理总结笔记", priority="high", status="todo")
    t3 = Task(p2.id, 3, "部署个人网站", priority="low", status="done")
    tasks = [t1, t2, t3]

    print("=" * 45)
    print(f"【任务列表】共有 {len(tasks)} 个任务：\n")
    for task in tasks:
        task.display_info()
        print()

    # 3. 测试服务层查询功能
    print("=" * 45)
    print("【服务层功能测试】")
    print("=" * 45)

    # 3.1 根据 ID 查找项目（正常查找与未找到边界）
    found_p = get_project_by_id(projects, 1)
    print(f"-> 查找 ID=1 的项目: {found_p.name if found_p else '未找到'}")

    not_found_p = get_project_by_id(projects, 999)
    print(f"-> 查找 ID=999 的项目: {not_found_p}")

    # 3.2 筛选项目
    active_projects = filter_projects_by_status(projects, "active")
    print(f"-> active 状态的项目数: {len(active_projects)}")

    # 3.3 查找指定项目的所有任务
    p1_tasks = get_tasks_by_project_id(tasks, p1.id)
    print(f"-> 项目 #{p1.id} 下的任务数: {len(p1_tasks)}")

    # 3.4 查找紧急未完成任务（high priority）
    urgent_tasks = get_high_priority_tasks(tasks)
    print(f"-> 紧急未完成任务数: {len(urgent_tasks)}")
    for ut in urgent_tasks:
        print(f"   * [紧急] #{ut.task_id} {ut.title}")

    print()

    # 4. 测试状态流转与异常防御
    print("=" * 45)
    print("【任务状态流转与异常测试】")
    print("=" * 45)

    print("-> 将任务 #1 状态更新为 done...")
    t1.update_status("done")
    t1.display_info()
    print()

    print("-> 尝试传入非法状态 'unknown_status'...")
    try:
        t1.update_status("unknown_status")
    except InvalidDataError as e:
        print(f"-> [成功拦截非法操作] 捕获到预期异常: {e}")

    print()

    # 5. 测试持久化保存与反序列化恢复
    print("=" * 45)
    print("【持久化保存功能测试】")
    print("=" * 45)

    project_save_file_path = str(DATA_DIR / "project.json")
    task_save_file_path = str(DATA_DIR / "task.json")

    # 5.1 保存前通过 to_dict() 将对象列表序列化为字典列表
    save_data(project_save_file_path, [p.to_dict() for p in projects])
    save_data(task_save_file_path, [t.to_dict() for t in tasks])

    # 5.2 读取后通过 from_dict() 将字典列表反序列化为对象列表
    projects_loaded = [Project.from_dict(d) for d in load_data(project_save_file_path)]
    print(f"【从 JSON 恢复的项目对象】共 {len(projects_loaded)} 个：")
    for p in projects_loaded:
        print(f"  - #{p.id} {p.name} ({p.status})")
    print()

    tasks_loaded = [Task.from_dict(d) for d in load_data(task_save_file_path)]
    print(f"【从 JSON 恢复的任务对象】共 {len(tasks_loaded)} 个：")
    for t in tasks_loaded:
        print(f"  - #{t.task_id} {t.title} ({t.status})")
    print()


if __name__ == "__main__":
    main()
