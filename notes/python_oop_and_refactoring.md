# Python 面向对象重构与实战避坑笔记

本文档总结了将「AI 项目管理与任务记录系统 (CLI)」从第一周的**字典（dict）+ 函数**版本重构成**面向对象（`class Project` / `class Task`）**版本过程中遇到的典型问题、核心原理与最佳实践。

---

## 目录

- [一、 `self` 与 `__init__` 的本质（从“返回字典”到“装配对象”）](#一-self-与-__init__-的本质从返回字典到装配对象)
  - [1.1 `__init__` 严禁写 `return`](#11-__init__-严禁写-return)
  - [1.2 对象方法不需要再传自身实例参数](#12-对象方法不需要再传自身实例参数)
  - [1.3 实例方法内部访问属性必须带 `self.`](#13-实例方法内部访问属性必须带-self)
- [二、 默认参数在定义时求值的陷阱（ID 自增失效）](#二-默认参数在定义时求值的陷阱id-自增失效)
- [三、 构造防御与方法精简](#三-构造防御与方法精简)
  - [3.1 在 `__init__` 中前置卫语句校验](#31-在-__init__-中前置卫语句校验)
  - [3.2 移除多余的 `create_project` 方法](#32-移除多余的-create_project-方法)
- [四、 序列化、时间格式与前向引用细节](#四-序列化时间格式与前向引用细节)
  - [4.1 `datetime.now()` 与小写 `%d`](#41-datetimenow-与小写-d)
  - [4.2 类内前向引用类型标注](#42-类内前向引用类型标注)
  - [4.3 `from_dict` 使用 `data.get()` 兜底](#43-from_dict-使用-dataget-兜底)
- [五、 `@classmethod`（类方法）与备用构造器](#五-classmethod类方法与备用构造器)
  - [5.1 为什么需要 `@classmethod`？](#51-为什么需要-classmethod)
  - [5.2 为什么不先建“假对象”再调用 `from_dict`？](#52-为什么不先建假对象再调用-from_dict)
- [六、 重构清理的安全顺序](#六-重构清理的安全顺序)

---

## 一、 `self` 与 `__init__` 的本质（从“返回字典”到“装配对象”）

### 1.1 `__init__` 严禁写 `return`

#### ❌ 常见踩坑代码
```python
class Task:
    def __init__(self, project_id, task_id, title):
        task = {"project_id": project_id, "task_id": task_id, "title": title}
        return task  # TypeError: __init__() should return None, not 'dict'
```

#### 🔍 核心原理与原因
- 面向过程的函数像“工厂”，输入参数并 `return` 一个新字典。
- 在面向对象中，调用 `Task(...)` 时，Python 已经先在内存中创建好了一个空白实体，并把它作为 `self` 传给 `__init__`。
- `__init__` 的职责只是**给 `self` 绑定属性**，不能有任何返回值（只能返回 `None`）。

#### ✅ 正确写法
```python
class Task:
    def __init__(self, project_id: int, task_id: int, title: str) -> None:
        self.project_id = project_id
        self.task_id = task_id
        self.title = title
```

---

### 1.2 对象方法不需要再传自身实例参数

#### ❌ 常见踩坑代码
```python
def update_status(self, task, new_status: str):
    task["status"] = new_status
```

#### 🔍 核心原理与原因
当外部执行 `t1.update_status("done")` 时，Python 会自动把 `t1` 作为第一个参数 `self` 传入。`self` 就是当前这个任务对象本身，不需要也不应该再额外传入 `task` 参数。

#### ✅ 正确写法
```python
def update_status(self, new_status: str) -> None:
    self.status = new_status
```

---

### 1.3 实例方法内部访问属性必须带 `self.`

#### ❌ 常见踩坑代码
```python
def to_dict(self) -> dict:
    return {"title": title}  # NameError: name 'title' is not defined
```

#### ✅ 正确写法
```python
def to_dict(self) -> dict:
    return {"title": self.title}
```

---

## 二、 默认参数在定义时求值的陷阱（ID 自增失效）

#### ❌ 常见踩坑代码
```python
_next_id = 1

class Project:
    def __init__(self, name: str, id: int = _next_id):
        self.id = id
```

#### 🔍 核心原理与原因
Python 函数的**默认参数只在函数定义时求值一次**。`id: int = _next_id` 会在定义 `Project.__init__` 的那一刻就把 `id` 的默认值永久绑定为 `1`。即使后续 `_next_id` 递增到 2、3、4，不传 `id` 时新建的对象依然全都是 `1`。

#### ✅ 正确写法
使用 `id: int | None = None` 作为哨兵值，在 `__init__` 内部动态分配并推进类属性 `_next_id`；同时在外部加载了更大的 ID（如从 JSON 恢复 `#10`）时，同步推进 `_next_id` 防止后续新建项目 ID 冲突：
```python
class Project:
    _next_id: int = 1

    def __init__(self, name: str, id: int | None = None) -> None:
        if id is None:
            self.id = Project._next_id
            Project._next_id += 1
        else:
            self.id = id
            if id >= Project._next_id:
                Project._next_id = id + 1
```

---

## 三、 构造防御与方法精简

### 3.1 在 `__init__` 中前置卫语句校验
在 `__init__` 开头校验 `status` 和 `priority` 是否在合法集合内，保证任何时候都不会构造出处于非法状态的 `Project` 或 `Task` 对象。

### 3.2 移除多余的 `create_project` 方法
调用 `Project("个人博客")` 本身就是在创建项目对象，不需要再在类里面定义一个返回字典的 `create_project()` 方法。

---

## 四、 序列化、时间格式与前向引用细节

### 4.1 `datetime.now()` 与小写 `%d`
- ❌ `datetime.strftime("%Y-%m-%D %H:%M:%S")`：漏掉 `.now()` 会报 `TypeError`，且 `%D` 是美式日期简写（如 `11/30/26`）。
- ✅ `datetime.now().strftime("%Y-%m-%d %H:%M:%S")`：小写 `%d` 才表示两位日期。

### 4.2 类内前向引用类型标注
- ❌ 在 `class Task` 内部写 `def from_dict(cls, data: dict) -> Task:`：类定义尚未结束时，Python 无法解析 `Task` 符号，会报 `NameError`。
- ✅ 使用前向引用字符串：`-> "Task"`。

### 4.3 `from_dict` 使用 `data.get()` 兜底
从 JSON 反序列化时，对可选字段（如 `description`、`priority`、`status`、`created_at`、`done_at`）使用 `data.get(...)` 提供默认值，避免旧版本数据缺少字段时抛出 `KeyError`。

---

## 五、 `@classmethod`（类方法）与备用构造器

### 5.1 为什么需要 `@classmethod`？
- **实例方法（`self`）**：必须先有实例才能调用（如 `p.display_info()`）。
- **类方法（`cls`）**：绑定在类本身上，不需要先创建实例，直接通过 **`类名.方法名()`** 调用（如 `Project.from_dict(d)`）。`cls` 代表类本身，`cls(...)` 等价于调用 `Project(...)`。
- 常见用途就是作为**备用构造器（Alternative Constructor）**，与 `datetime.now()`、`dict.fromkeys()` 同理。

### 5.2 为什么不先建“假对象”再调用 `from_dict`？
即为什么不写成 `p = Project("占位"); p = p.from_dict(d)`：
1. **污染自增 ID**：创建“占位”对象时，`Project._next_id` 会被白白消耗 +1。
2. **浪费资源且语义别扭**：为了调一个方法，先造一个假对象再立刻丢弃。
3. **无法优雅批量转换**：有了 `@classmethod`，才能直接用列表推导式 `[Project.from_dict(d) for d in data]` 一行完成 JSON 批量反序列化。

---

## 六、 重构清理的安全顺序

从“函数 + 字典”迁移到“类 + 对象”时，直接删除旧函数会导致仍在导入它们的 `main.py` 报 `ImportError`。正确顺序是：
1. 在模型层写好新类（暂时保留旧函数过渡）；
2. 适配 `services/` 和 `main.py` 切换到新类与 `to_dict()` / `from_dict()`；
3. 运行 `python -m project_manager.main` 验证全流程通过；
4. 删除模型层中已被替代的旧函数与过时注释。
