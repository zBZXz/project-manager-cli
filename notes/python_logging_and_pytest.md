# Python 日志模块（logging）与 pytest 单元测试实战笔记

本文档总结了在「AI 项目管理与任务记录系统 (CLI)」中接入 **`logging` 统一日志** 与编写 **`pytest` 全链路单元测试**（模型层、服务层、持久化层）过程中遇到的典型问题与工程实践经验。

---

## 目录

- [一、 `logging` 统一日志配置与常见坑](#一-logging-统一日志配置与常见坑)
  - [1.1 为什么用 `logging` 替代 `print`？](#11-为什么用-logging-替代-print)
  - [1.2 防止日志重复打印：`if not logger.handlers:`](#12-防止日志重复打印if-not-loggerhandlers)
  - [1.3 避免导入副作用与 Windows 中文乱码](#13-避免导入副作用与-windows-中文乱码)
- [二、 `pytest` 配置与模块导入问题](#二-pytest-配置与模块导入问题)
  - [2.1 `pytest.ini` 解决 `ModuleNotFoundError`](#21-pytestini-解决-modulenotfounderror)
- [三、 单元测试设计与隔离经验](#三-单元测试设计与隔离经验)
  - [3.1 使用 `@pytest.fixture` 隔离可变状态](#31-使用-pytestfixture-隔离可变状态)
  - [3.2 使用 `tmp_path` 隔离文件持久化测试](#32-使用-tmp_path-隔离文件持久化测试)
  - [3.3 避免测试顺序依赖与跨秒偶发失败](#33-避免测试顺序依赖与跨秒偶发失败)
  - [3.4 异常与边界条件测试：`pytest.raises`](#34-异常与边界条件测试pytestraises)

---

## 一、 `logging` 统一日志配置与常见坑

### 1.1 为什么用 `logging` 替代 `print`？
- **分级管理**：区分 `INFO`（正常落盘）、`WARNING`（文件不存在/JSON 损坏降级为空列表）等重要程度。
- **定位来源**：在各模块中通过 `get_logger(__name__)` 传入模块名，日志格式 `%(asctime)s | %(levelname)s | %(name)s | %(message)s` 会自动标明是哪个模块输出的。
- **双端输出**：同时挂载 `StreamHandler`（控制台）和 `FileHandler`（追加写入 `project_manager/logs/app.log`），便于开发调试与事后排查。

### 1.2 防止日志重复打印：`if not logger.handlers:`
`logging.getLogger(name)` 按名称返回全局单例。如果每次调用 `get_logger` 都直接 `addHandler(...)`，同一条日志会被打印多遍。因此必须在添加处理器前加判断：
```python
if not logger.handlers:
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
```

### 1.3 避免导入副作用与 Windows 中文乱码
- **延迟建目录**：将 `LOG_DIR.mkdir(parents=True, exist_ok=True)` 放在 `if not logger.handlers:` 内部，避免外部仅仅 `import` 模块时就自动创建目录。
- **指定 `encoding="utf-8"`**：Windows 下默认编码常为 GBK，创建 `FileHandler` 时必须显式传入 `encoding="utf-8"`，防止中文日志乱码。

---

## 二、 `pytest` 配置与模块导入问题

### 2.1 `pytest.ini` 解决 `ModuleNotFoundError`
直接运行 `pytest` 时，工作目录不一定自动加入 `sys.path`，容易出现 `ModuleNotFoundError: No module named 'project_manager'`。

在项目根目录创建 `pytest.ini` 后即可统一解决：
```ini
[pytest]
pythonpath = .
testpaths = tests
```
这样无论在终端直接执行 `pytest` 还是 IDE 触发测试，都能稳定识别 `project_manager` 包。

---

## 三、 单元测试设计与隔离经验

### 3.1 使用 `@pytest.fixture` 隔离可变状态
服务层的 `update_project`、`delete_project`、`update_task`、`delete_task` 会**原地修改**传入的列表和对象属性。
- 如果多个测试共享同一个全局列表，前一个 `delete` 会导致后一个测试找不到数据。
- 通过 `@pytest.fixture`（如 `sample_projects`、`sample_tasks`）为每个测试函数生成全新副本，保证用例之间完全独立、可任意顺序执行。

### 3.2 使用 `tmp_path` 隔离文件持久化测试
测试 `json_storage.py` 的 `save_data` / `load_data` 时，绝不能直接读写 `project_manager/data/*.json` 真实数据文件。
- 使用 `pytest` 内置的 `tmp_path: Path` fixture，框架会自动为每个测试创建独立的临时目录并在之后清理。
- 可以放心测试：中文读写、自动创建嵌套父目录、文件不存在返回 `[]`、空文件或损坏 JSON 容错返回 `[]`，以及 `Project`/`Task` 完整往返（round-trip）恢复。

### 3.3 避免测试顺序依赖与跨秒偶发失败
- **自增 ID 断言**：`Project._next_id` 是类属性，受前置测试影响。断言自增逻辑时使用相对差值 `assert p2.id == p1.id + 1`，或通过 `sample_projects[0].id` 动态获取 ID，不硬编码 `id == 1`。
- **时间戳断言**：`created_at` / `updated_at` 精确到秒，若测试刚好跨秒执行会导致与 `datetime.now()` 字符串比对失败。因此仅断言 `isinstance(p.created_at, str) and p.created_at` 或 `done_at is not None` 即可。

### 3.4 异常与边界条件测试：`pytest.raises`
除了验证正常路径（Happy Path），每个核心函数都要覆盖异常与边界分支：
- 使用 `with pytest.raises(ProjectNotFoundError):`、`TaskNotFoundError`、`InvalidDataError` 精确断言预期异常，确保防御性卫语句生效。
- 筛选/查询接口（如 `get_high_priority_tasks`）专门构造“高优先级但状态为 `done`”的样本，验证过滤条件不会误包含已完成任务。
