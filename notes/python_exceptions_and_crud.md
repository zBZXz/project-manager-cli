# Python 自定义异常与服务层 CRUD 实战笔记

本文档总结了在「AI 项目管理与任务记录系统 (CLI)」中引入**自定义异常体系**、完善服务层 **更新（Update）与删除（Delete）** 功能过程中遇到的典型问题与设计模式。

---

## 目录

- [一、 自定义异常体系与继承实践](#一-自定义异常体系与继承实践)
  - [1.1 为什么需要自定义异常？](#11-为什么需要自定义异常)
  - [1.2 统一业务基类 + 子类细分](#12-统一业务基类--子类细分)
  - [1.3 踩坑：`super().__init` 漏写双下划线引发名称改写](#13-踩坑super__init-漏写双下划线引发名称改写)
- [二、 服务层 CRUD 与对象属性操作](#二-服务层-crud-与对象属性操作)
  - [2.1 对象实例不能使用字典下标 `target["xxx"]`](#21-对象实例不能使用字典下标-targetxxx)
  - [2.2 `update` 函数参数设计与默认值](#22-update-函数参数设计与默认值)
  - [2.3 更新操作同样需要合法性卫语句](#23-更新操作同样需要合法性卫语句)
- [三、 消除重复的时间赋值：`changed` 布尔标记模式](#三-消除重复的时间赋值changed-布尔标记模式)

---

## 一、 自定义异常体系与继承实践

### 1.1 为什么需要自定义异常？
- **精准区分错误原因**：如果所有错误都抛 `ValueError`，外层 `try...except` 无法分辨“ID 不存在”还是“状态传错”。
- **避免返回 `None` 延迟报错**：查找不到对象时若直接返回 `None` 而不报错，一旦调用方忘记判空，就会在后续访问 `target.name` 时才报 `AttributeError`，排查链路变长。

### 1.2 统一业务基类 + 子类细分
```python
class ProjectManagerError(Exception):
    """项目管理系统业务异常基类。"""

class ProjectNotFoundError(ProjectManagerError):
    def __init__(self, project_id: int) -> None:
        self.project_id = project_id
        super().__init__(f"项目 #{project_id} 不存在")

class InvalidDataError(ProjectManagerError):
    """直接继承 Exception 接收自定义错误消息的能力，无需重写 __init__。"""
```
调用方既可以精准捕获 `except ProjectNotFoundError:`，也可以用 `except ProjectManagerError:` 统一兜底所有业务异常。

### 1.3 踩坑：`super().__init` 漏写双下划线引发名称改写
- ❌ `super().__init(message)`：以双下划线开头、但未以双下划线结尾的名称会被 Python 触发**私有名称改写（Name Mangling）**，报错 `AttributeError: 'super' object has no attribute '_TaskNotFoundError__init'`。
- ✅ `super().__init__(message)`：魔术方法必须严格成对使用双下划线。

---

## 二、 服务层 CRUD 与对象属性操作

### 2.1 对象实例不能使用字典下标 `target["xxx"]`
#### ❌ 常见踩坑代码
```python
target["name"] = name       # TypeError: 'Project' object does not support item assignment
target["update_at"] = now   # 既用错了下标，属性名还少写了 d
```

#### ✅ 正确写法
当数据模型已重构成 `class Project` / `class Task` 后，服务层拿到的 `target` 是**对象实例**，必须通过**点号 `.`** 访问和修改属性：
```python
target.name = name
target.updated_at = now
```

### 2.2 `update` 函数参数设计与默认值
- **必传定位参数放最前**：如 `update_task(tasks, task_id, ...)`，与 `update_project(projects, project_id, ...)` 保持一致。
- **可选修改字段全部默认 `= None`**：这样调用方只想改标题时，可以只传 `update_task(tasks, 1, title="新标题")`，无需传满所有参数。
- **返回更新后的对象**：`return target` 方便调用方链式使用或单元测试断言。

### 2.3 更新操作同样需要合法性卫语句
构造对象时校验了 `priority` 和 `status`，在 `update_task` 修改 `priority` 时同样要校验 `VALID_TASK_PRIORITIES`，防止非法值绕过构造阶段进入对象。

---

## 三、 消除重复的时间赋值：`changed` 布尔标记模式

当更新函数有多个可选字段时，如果在每个 `if` 分支里都写一遍 `target.updated_at = now`，代码会非常冗余且容易漏写。

#### ✅ 推荐写法：使用 `changed` 标记统一收口
```python
changed = False
if name is not None:
    target.name = name
    changed = True
if description is not None:
    target.description = description
    changed = True
if status is not None:
    target.update_status(status)  # 内部已刷新 updated_at

# 仅在普通字段确实发生变更时，统一刷新一次更新时间
if changed:
    target.updated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
```
*(注意：`Task` 模型只有 `created_at` 和 `done_at`，没有 `updated_at` 字段，因此 `update_task` 中无需额外维护更新时间。)*
