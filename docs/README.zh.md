<!-- CUBRID-LAB-ICON:START -->
<p align="center">
  <a href="https://github.com/cubrid-lab/brand"><img src="https://raw.githubusercontent.com/cubrid-lab/brand/e55990a6a0b2c3b0d133985951d41e42b62a8588/dist/icons/sqlalchemy-cubrid.svg" alt="sqlalchemy-cubrid icon (CUBRID Lab brand repository)" width="120"></a>
</p>
<!-- CUBRID-LAB-ICON:END -->

# sqlalchemy-cubrid

> 🌐 Community translation of [README.md](https://github.com/cubrid-lab/sqlalchemy-cubrid/blob/main/README.md) — English is canonical; this translation may lag behind the original. The `translation-sync` CI check flags drift, and maintainers open resync PRs.

**适用于 CUBRID 数据库的 SQLAlchemy 2.0–2.1 方言** — 为 SQLAlchemy 与 CUBRID 特有类型提供 Python ORM、模式反射、Alembic 迁移和类型映射。

[🇰🇷 한국어](README.ko.md) · [🇺🇸 English](https://github.com/cubrid-lab/sqlalchemy-cubrid/blob/main/README.md) · [🇨🇳 中文](README.zh.md) · [🇮🇳 हिन्दी](README.hi.md) · [🇩🇪 Deutsch](README.de.md) · [🇷🇺 Русский](README.ru.md)

<!-- BADGES:START -->
[![PyPI version](https://img.shields.io/pypi/v/sqlalchemy-cubrid)](https://pypi.org/project/sqlalchemy-cubrid)
[![python version](https://img.shields.io/pypi/pyversions/sqlalchemy-cubrid)](https://www.python.org)
[![ci workflow](https://github.com/cubrid-lab/sqlalchemy-cubrid/actions/workflows/ci.yml/badge.svg)](https://github.com/cubrid-lab/sqlalchemy-cubrid/actions/workflows/ci.yml)
[![integration-full workflow](https://github.com/cubrid-lab/sqlalchemy-cubrid/actions/workflows/integration-full.yml/badge.svg)](https://github.com/cubrid-lab/sqlalchemy-cubrid/actions/workflows/integration-full.yml)
[![license](https://img.shields.io/github/license/cubrid-lab/sqlalchemy-cubrid)](https://github.com/cubrid-lab/sqlalchemy-cubrid/blob/main/LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/cubrid-lab/sqlalchemy-cubrid)](https://github.com/cubrid-lab/sqlalchemy-cubrid)
[![docs](https://img.shields.io/badge/docs-GitHub%20Pages-blue)](https://cubrid-lab.github.io/sqlalchemy-cubrid/)
<!-- BADGES:END -->

---

> **状态：Production/Stable** — `sqlalchemy-cubrid` 是持续维护的 CUBRID SQLAlchemy 方言，支持 SQLAlchemy 2.0–2.1 和 CUBRID 10.2–11.4。
> **注意：**1.0.0 之前的版本编号不一致（0.x、2.x），规范的版本历史从 1.0.0 开始。

## 从这里开始

CUBRID 是**需要单独运行的数据库服务器**。安装
`sqlalchemy-cubrid` 或 `pycubrid` 并不会安装 CUBRID，也不会自动创建数据库。
如果是第一次使用，请先阅读[首次连接 CUBRID 的教程](QUICKSTART.md)（英文）：
使用现有数据库或临时的本地 Docker 实验环境，安装推荐的
`sqlalchemy-cubrid[pycubrid]`，完成第一条查询并保存第一行数据。
本页其余部分可在连接成功后作为参考。

## 为什么选择 sqlalchemy-cubrid？

CUBRID 是一款高性能开源关系型数据库，在韩国公共部门和企业应用中被广泛采用。
此前一直没有一个积极维护、支持现代 2.0–2.1 API 的 SQLAlchemy 方言。

**sqlalchemy-cubrid** 填补了这一空白：

- 完整的 SQLAlchemy 2.0–2.1 方言，支持**语句缓存**和 **PEP 561 类型标注**
- **庞大的离线测试套件** —— 无需数据库即可运行；CI 在 `offline-tests` 任务中强制执行至少 95% 的行覆盖率（`--cov-fail-under=95`）
- **并发压力测试** —— 已在真实 CUBRID 上验证 `QueuePool` 同步线程和 `asyncio.gather` 工作负载
- **面向 SQLAlchemy 2.1 的兼容层** —— 私有 API 访问封装在 `_compat.py` 中；依赖范围为 `>=2.0.53,<2.2`，覆盖 SA 2.0 和 2.1
- 在 **Python 3.11 -- 3.15** 上测试 **4 个 CUBRID 版本**（10.2、11.0、11.2、11.4）
- CUBRID 特有的 DML 构造：`ON DUPLICATE KEY UPDATE`、`MERGE`、`REPLACE INTO`
- 开箱即用的 Alembic 迁移支持
- **三种驱动选项** —— 纯 Python（`cubrid+pycubrid://`，推荐）、异步纯 Python（`cubrid+aiopycubrid://`）或 CUBRIDdb C 扩展（`cubrid://` / `cubrid+cubriddb://`）

## 支持状态

- **状态**：Production/Stable [![PyPI version](https://img.shields.io/pypi/v/sqlalchemy-cubrid)](https://pypi.org/project/sqlalchemy-cubrid)
- 支持范围：SQLAlchemy `>=2.0.53,<2.2`，CUBRID `10.2`、`11.0`、`11.2`、`11.4`，Python `3.11`–`3.15`
- 普通 PR 在一个 Ubuntu/Python 3.12 任务中运行完整离线测试，并要求至少 95% 的覆盖率；高风险变更增加 Python 3.14/CUBRID 11.4 的真实数据库集成测试。主分支和每周有变更时的运行还会增加 Python 3.11/CUBRID 10.2 集成测试，并在最早和最新受支持的 Python 版本（3.11、3.15）上运行离线测试。完整的受支持集成矩阵仍通过手动触发和发布门禁运行。详见 [CI 执行策略](CI_POLICY.md)。
- SQLAlchemy 预发布版本的参考性 canary 任务会记录实际安装的版本；一次通过本身并不能证明与 2.2 beta 兼容（参见 [#778](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/778)）。
- 功能边界和不支持的特性见[已知限制](#已知限制)。

## 架构

```mermaid
flowchart TD
    app["Application"] --> sa["SQLAlchemy Core/ORM"]
    sa --> dialect["CubridDialect"]
    dialect --> pycubrid["pycubrid driver"]
    dialect --> cext["CUBRIDdb driver"]
    dialect --> aio["pycubrid.aio async driver"]
    pycubrid --> server["CUBRID Server"]
    cext --> server
    aio --> server
```

Broker、CAS 与 CCI 的路径请参见[完整通信架构](ARCHITECTURE.md#end-to-end-communication-architecture)（英文）。

CUBRID 数据库服务器版本、CUBRIDdb 的 GitHub 源码标签、PyPI 包发布版本以及已安装的驱动版本是不同的标识，不能混为一谈。详见[服务器与驱动版本术语](DRIVER_COMPAT.md#server-driver-and-distribution-versions)。

```mermaid
flowchart TD
    expr["SQL Expression"] --> compiler["CubridSQLCompiler"] --> sql["SQL String"]
```

## 环境要求

**Python 3.10 支持已结束：**Python 3.10 于 2026-10-01 结束上游维护（[PEP 619](https://peps.python.org/pep-0619/#310-lifespan)）。1.8.x 和 1.9.x 系列支持 Python 3.10，1.9.0 已提前通知这一变更。从 1.10.0 起，本包要求 Python 3.11 或更高版本，因此 Python 3.10 上的 `pip` 会继续安装 1.9.x。升级本包前，请先升级解释器、重建虚拟环境并验证应用。

- Python 3.11 或更高版本
- SQLAlchemy 2.0.53 – 2.1
- **推荐：**[pycubrid](https://github.com/cubrid-lab/pycubrid)（纯 Python，同步及异步；`cubrid+pycubrid://`）
- **可选：**CUBRIDdb C 扩展（`cubrid://`），有两种受支持的安装方式：`pip install "sqlalchemy-cubrid[cubriddb]"`（或 `[cubrid]`）安装 PyPI 上的 `CUBRID-Python` 9.3.0，或从 CI 中测试的 [cubrid-python v11.3.0.51](https://github.com/CUBRID/cubrid-python) 源码发布版构建。PyPI 9.3.0 不属于必需 CI 的验证范围；手动触发的任务尚未通过完整集成测试，且有已知限制（参阅[驱动兼容性说明](DRIVER_COMPAT.md)）。

## 安装

```bash
pip install sqlalchemy-cubrid
```

使用纯 Python 驱动（同步和异步）：

```bash
pip install "sqlalchemy-cubrid[pycubrid]"
```

`[pycubrid]` extra 同时支持 `cubrid+pycubrid://` 和 `cubrid+aiopycubrid://`，
并包含 SQLAlchemy 的 `asyncio` extra（`greenlet`）。如果没有兼容的 wheel，
安装 `greenlet` 可能需要构建工具。

包含 Alembic 支持：

```bash
pip install "sqlalchemy-cubrid[alembic]"
```

若使用 CUBRIDdb C 扩展驱动（默认的 `cubrid://` URL，或明确指定驱动的 `cubrid+cubriddb://`），可以选择两种受支持的安装方式之一：

```bash
pip install "sqlalchemy-cubrid[cubriddb]"   # PyPI CUBRID-Python 9.3.0（也可用 [cubrid]）
```

也可以从 [cubrid-python](https://github.com/CUBRID/cubrid-python) 的 v11.3.0.51 源码发布版构建 CUBRIDdb，CI 测试的是这一构建；详见[从源码构建 CUBRIDdb](DRIVER_COMPAT.md#building-cubriddb-from-source)。

> **PyPI 9.3.0 驱动存在已知限制。**它不属于必需 CI 的验证范围；在 CUBRID 11.4、Python 3.12 上手动触发的任务仍有部分集成测试失败：该驱动无法绑定 `bytes`，会将约束违反报告为 `DatabaseError`，并将绑定参数作为字符串发送，导致服务器拒绝递归 CTE 和 `SET` 值中的参数。方言会将它返回的 `BIGINT` 转为 `int`，并将分页 `LIMIT` 值直接写入 SQL。首次连接时，如果检测到 CUBRIDdb 早于 11.3，会发出 `SAWarning`。详见[已知限制](DRIVER_COMPAT.md#pypi-cubrid-python-93x-known-limitations)。这条驱动线仍受支持，但尚未通过验证，其他 CUBRID/Python 组合也未验证；见[驱动验证状态](SUPPORT_MATRIX.md#driver-verification)。新项目建议使用纯 Python 的 `[pycubrid]` 驱动（`cubrid+pycubrid://` URL）。

<img src="https://raw.githubusercontent.com/cubrid-lab/sqlalchemy-cubrid/main/docs/demo.gif" alt="sqlalchemy-cubrid 使用演示" width="100%"/>

## 快速开始

以下简短示例假设已有一个运行中的 `demodb` 数据库，`dba` 账号的密码为 `password`；请将连接 URL 换成自己的配置。[首次连接教程](QUICKSTART.md)使用的是无密码的本地实验数据库 `testdb`。ORM 示例会创建 `users` 表；异步插入示例则创建并删除自己专用的表。

### Core（连接级别）

```python
from sqlalchemy import create_engine, text

engine = create_engine("cubrid+pycubrid://dba:password@localhost:33000/demodb")

with engine.connect() as conn:
    result = conn.execute(text("SELECT 1"))
    print(result.scalar())
```

### ORM（会话级别）

```python
from sqlalchemy import create_engine, String
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(200), unique=True)


engine = create_engine("cubrid+pycubrid://dba:password@localhost:33000/demodb")
Base.metadata.create_all(engine)

with Session(engine) as session:
    user = User(name="Alice", email="alice@example.com")
    session.add(user)
    session.commit()
```

### Async

异步驱动使用 `cubrid+aiopycubrid://`。下面两个示例都是完整程序：分别保存为给定文件名后，用 `python` 运行。代码在 `async def main()` 中执行，由 `asyncio.run(main())` 启动；普通脚本中不能在函数外使用 `await` 或 `async with`，否则会产生 `SyntaxError`。两个示例均在运行中的事件循环内创建引擎，并确保等待 `engine.dispose()` 完成。

将以下代码保存为 `async_first_query.py`，运行 `python async_first_query.py`：

```python
import asyncio

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine


async def main() -> None:
    # Create the engine inside the running event loop, and always dispose of it.
    engine = create_async_engine("cubrid+aiopycubrid://dba:password@localhost:33000/demodb")
    try:
        async with AsyncSession(engine) as session:
            result = await session.execute(text("SELECT 1 + 1"))
            print(result.scalar())
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
```

程序会输出数据库计算得到的值 `2`。

#### 异步插入并获取主键

CUBRID 没有 `RETURNING` 子句。使用 ORM 插入时，在事务块中调用 `await session.flush()`：它会发送 INSERT，并在提交之前将自增主键写入对象。

将以下代码保存为 `async_insert_id.py`，运行 `python async_insert_id.py`。程序会创建专用表 `sqlalchemy_async_example_notes`，插入一行，在新会话中读回，再删除该表；语句失败或按 Ctrl+C 中断时也会执行清理。如果同名表已存在，程序会在第一条语句处以 `Class dba.sqlalchemy_async_example_notes already exists` 报错，并保留原表。

```python
import asyncio

from sqlalchemy import String, select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Note(Base):
    # A table that belongs to this example; the comment marks it as such.
    __tablename__ = "sqlalchemy_async_example_notes"
    __table_args__ = {"comment": "created by the sqlalchemy-cubrid async README example"}
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    note: Mapped[str] = mapped_column(String(100))


async def main() -> None:
    engine = create_async_engine("cubrid+aiopycubrid://dba:password@localhost:33000/demodb")
    try:
        async with engine.begin() as conn:
            # checkfirst=False: stop with an error instead of reusing an existing table.
            await conn.run_sync(Base.metadata.create_all, checkfirst=False)
        try:
            async with AsyncSession(engine) as session:
                async with session.begin():  # commits when the block ends
                    note = Note(note="saved from asyncio")
                    session.add(note)
                    await session.flush()  # sends the INSERT and sets note.id, before the commit
                    print(f"Inserted id={note.id}")
                    note_id = note.id
            async with AsyncSession(engine) as session:  # a new session sees the committed row
                saved = await session.scalar(select(Note.note).where(Note.id == note_id))
                print(f"Read back: {saved}")
        finally:
            # Drop only the table this run created.
            async with engine.begin() as conn:
                await conn.run_sync(Note.__table__.drop)
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
```

程序会输出生成的主键及新会话读回的行。主键可能随数据库和运行次数而变化：

```text
Inserted id=1
Read back: saved from asyncio
```

如果进程在建表与删表之间被强制终止（例如 `kill -9`），表会残留，下次运行会以 `already exists` 停止。表注释 `created by the sqlalchemy-cubrid async README example` 可用于确认其来源；确认后可执行 `DROP TABLE sqlalchemy_async_example_notes` 删除。

如果直接使用 Core 插入并需要自增主键，请在语句执行后运行 `SELECT LAST_INSERT_ID()`（参见[已知限制](#已知限制)）。

## 功能特性

- 为 SQLAlchemy 标准类型和 CUBRID 特有类型提供类型映射 —— 数值、字符串、日期/时间、位、LOB、集合和 JSON 类型
- SQL 编译 -- SELECT、JOIN、CAST、LIMIT/OFFSET、子查询、CTE、窗口函数
- DML 扩展 -- `ON DUPLICATE KEY UPDATE`、`MERGE`、`REPLACE INTO`、`FOR UPDATE`、`TRUNCATE`
- DDL 支持 -- `COMMENT`、`IF NOT EXISTS` / `IF EXISTS`、`AUTO_INCREMENT`
- 模式反射 -- 表、视图、列、主键、外键、索引、唯一约束、注释
- 通过 `CubridImpl` 提供 Alembic 迁移（加载方言时自动注册）
- 支持 CUBRID 的三种 MVCC 隔离级别 — `READ COMMITTED`（默认）、`REPEATABLE READ`、`SERIALIZABLE`
- Async 支持 —— 通过 pycubrid.aio 使用 `create_async_engine("cubrid+aiopycubrid://...")`

## 已知限制

- **不支持 `RETURNING`** —— 不支持 `INSERT/UPDATE/DELETE ... RETURNING`；ORM 可用 `await session.flush()` 将 `id` 写入对象（参见 [Async 快速开始](#async)）；Core 则在语句执行后使用 `cursor.lastrowid` / `SELECT LAST_INSERT_ID()`。
- **不支持 SQLAlchemy `Sequence`** —— 生成主键使用 `AUTO_INCREMENT`；服务器 `SERIAL` 对象与 `SEQUENCE` 集合不同。
- **每个连接只有一个有效 schema** —— 方言识别连接的默认 schema；`get_schema_names()` 只报告该 schema，各反射方法对 `schema=` 的处理保持一致（默认 schema 正常反射，其他 schema 返回空的表/视图列表）。不支持通过 owner 限定名称进行跨 schema 反射。
- **未提交的 DDL 会持有模式锁** —— CUBRID 的 DDL 是事务性的（`ROLLBACK` 可撤销；只有方言已关闭的客户端自动提交才会提前提交它），因此默认情况下整个 Alembic 升级是一个事务（`transactional_ddl = True`），在提交前会一直锁住涉及的表；耗时较长或针对大表的迁移请使用 `transaction_per_migration=True`
- **仅支持 SQLAlchemy 2.0–2.1** —— 上限为 `<2.2`；已有 SA 2.2 兼容层，但参考性的预发布 canary 尚未证明能够安装或兼容已发布的 2.2 beta（参见 [#778](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/778)；[架构详情](ARCHITECTURE.md)）。
- **Async 需要 pycubrid >= 1.8.0,<2.0** —— `cubrid+aiopycubrid://` 驱动需要本项目当前支持的 async 能力 pycubrid 包线
- **CARDINALITY() 不可用** —— `func.cardinality()` 会抛出 `CompileError` 并给出替代方案提示；CUBRID 服务器存在[已知缺陷](https://github.com/cubrid-lab/.github/issues/3)。
- **保留字自动加引号** —— 与 CUBRID 保留字重名的列（如 `day`、`count`、`value`）会在 DDL 中自动加双引号；参见[保留字列表](https://github.com/cubrid-lab/.github/issues/5)。
- **带时区类型的反射** —— CUBRID 的 `TIMESTAMPTZ`、`TIMESTAMPLTZ`、`DATETIMETZ`、`DATETIMELTZ` 会分别反射为 SQLAlchemy 类型 `sqlalchemy_cubrid.types.TIMESTAMPTZ` / `TIMESTAMPLTZ` / `DATETIMETZ` / `DATETIMELTZ`（各自的 `timezone=True`），不会合并成普通 `TIMESTAMP` / `DATETIME`（[#181](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/181)、[#442](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/442)）；详见[类型映射](TYPES.md#type-reflection-ischema_names-only)。

## 文档

| 指南 | 描述 |
|---|---|
| [首次连接](QUICKSTART.md) | 从这里开始：准备数据库、首次查询、保存第一行、排查首次连接问题 |
| [连接](CONNECTION.md) | 连接字符串、URL 格式、驱动设置、连接池调优 |
| [类型映射](TYPES.md) | 完整类型映射、CUBRID 特有类型、集合类型 |
| [DML 扩展](DML_EXTENSIONS.md) | ON DUPLICATE KEY UPDATE、MERGE、REPLACE INTO、查询跟踪 |
| [隔离级别](ISOLATION_LEVELS.md) | CUBRID 的三种 MVCC 隔离级别、配置 |
| [Alembic 迁移](ALEMBIC.md) | 设置、配置、限制、批量解决方案 |
| [功能支持](FEATURE_SUPPORT.md) | 与 MySQL、PostgreSQL、SQLite 的对比 |
| [ORM 指南](ORM_COOKBOOK.md) | 实用 ORM 示例、关系、查询 |
| [开发指南](DEVELOPMENT.md) | 开发设置、测试、Docker、覆盖率、CI/CD |
| [驱动兼容性](DRIVER_COMPAT.md) | CUBRID-Python 驱动版本和已知问题 |
| [故障排除](TROUBLESHOOTING.md) | 常见问题、错误解决方案、调试技巧 |
| [异步连接](CONNECTION.md#async-connection) | 使用 `cubrid+aiopycubrid://` 设置异步引擎 |

## 兼容性矩阵

| 组件 | 支持的版本 |
|---|---|
| Python | 3.11、3.12、3.13、3.14、3.15 |
| CUBRID | 10.2、11.0、11.2、11.4 |
| SQLAlchemy | 2.0–2.1 |
| Alembic | >=1.7.2 |
| pycubrid（sync） | >=1.8.0,<2.0 |
| pycubrid（async） | >=1.8.0,<2.0 |

## FAQ

### 如何通过 SQLAlchemy 连接到 CUBRID？

```python
from sqlalchemy import create_engine
engine = create_engine("cubrid+pycubrid://dba:password@localhost:33000/demodb")
```

推荐使用纯 Python 的 `pycubrid` 驱动：`create_engine("cubrid+pycubrid://dba:password@localhost:33000/demodb")`，无需 CUBRID 原生库。`[pycubrid]` extra 还会为 SQLAlchemy 的异步桥接安装 `greenlet`，没有兼容 wheel 时可能需要构建工具。默认的 `cubrid://` URL 使用 CUBRIDdb C 扩展驱动，它有两种受支持的安装方式：`[cubriddb]`（或 `[cubrid]`）extra 安装 PyPI 上的 `CUBRID-Python` 9.3.0（存在[已知限制](DRIVER_COMPAT.md#pypi-cubrid-python-93x-known-limitations)）；也可从 CI 测试的 cubrid-python v11.3.0.51 源码发布版构建。若要明确指定该驱动，请使用 `cubrid+cubriddb://`。

### sqlalchemy-cubrid 支持 SQLAlchemy 2.0–2.1 吗？

支持。sqlalchemy-cubrid 是为 SQLAlchemy 2.0–2.1 构建的，并支持 2.0 风格 API，包括 `Session.execute()`、带类型标注的 `Mapped[]` 列以及语句缓存。

### sqlalchemy-cubrid 支持 Alembic 迁移吗？

支持。请通过 `pip install "sqlalchemy-cubrid[alembic]"` 安装。CUBRID 迁移实现会在方言加载时自动注册，因此默认的 `env.py` 在同步 URL 下无需修改即可使用；`cubrid+aiopycubrid://` 请使用 Alembic 的异步模板（`alembic init -t async`）。CUBRID 的 DDL 是事务性的，因此默认情况下失败的 `alembic upgrade` 会整体回滚（包括版本号更新）；耗时较长或针对大表的迁移可设置 `transaction_per_migration=True`，在每个修订后提交。

### 支持哪些 Python 版本？

支持 Python 3.11、3.12、3.13、3.14 和 3.15（标准 GIL 构建）。

### CUBRID 支持 RETURNING 子句吗？

不支持。CUBRID 不支持 `INSERT ... RETURNING` 或 `UPDATE ... RETURNING`。请改用 `cursor.lastrowid` 或 `SELECT LAST_INSERT_ID()`。

### 如何在 CUBRID 中使用 ON DUPLICATE KEY UPDATE？

```python
from sqlalchemy import Column, Integer, MetaData, String, Table
from sqlalchemy_cubrid import insert

users = Table(
    "users",
    MetaData(),
    Column("id", Integer, primary_key=True),
    Column("name", String(50)),
)
stmt = insert(users).values(id=1, name="Alice").on_duplicate_key_update(name="Alice Updated")
```

### `cubrid://` 和 `cubrid+pycubrid://` 有什么区别？

`cubrid://` 使用需要编译的 C 扩展驱动（CUBRIDdb）。`cubrid+pycubrid://` 使用无需 CUBRID 原生库的纯 Python 驱动。`[pycubrid]` extra 包含 `greenlet`，没有兼容 wheel 时可能需要构建工具。`cubrid+aiopycubrid://` 使用纯 Python 驱动的异步变体，可与 `create_async_engine` 和 `AsyncSession` 一起使用。

> **建议：**新项目优先使用 `cubrid+pycubrid://`（纯 Python 驱动，无需 CUBRID 原生库）。`[pycubrid]` extra 的 `greenlet` 依赖可能需要构建工具。确实需要 C 扩展驱动时，使用 `cubrid+cubriddb://`，通过 `[cubriddb]` extra 安装，或从 cubrid-python v11.3.0.51 源码发布版构建。

### sqlalchemy-cubrid 支持 async 吗？

支持。请配合 pycubrid 异步驱动使用 `create_async_engine("cubrid+aiopycubrid://...")`。需要 `pycubrid>=1.8.0,<2.0`。两个 pycubrid 方言现在都会在 `pool_pre_ping` 中使用原生 `Connection.ping(False)` / `AsyncConnection.ping(False)`，所有 Core 和 ORM 功能都可在 `AsyncSession` 中使用。


## 相关项目

- [pycubrid](https://github.com/cubrid-lab/pycubrid) — 适用于 CUBRID 的纯 Python DB-API 2.0 驱动
- [cubrid-cookbook-python](https://github.com/cubrid-lab/cubrid-cookbook-python) — 面向 CUBRID 的生产级 Python 示例

## 路线图

项目方向和后续里程碑请参见 [`ROADMAP.md`](https://github.com/cubrid-lab/sqlalchemy-cubrid/blob/main/ROADMAP.md)。


## 贡献

贡献指南请参阅 [CONTRIBUTING.md](https://github.com/cubrid-lab/sqlalchemy-cubrid/blob/main/CONTRIBUTING.md)，开发环境设置请参阅 [docs/DEVELOPMENT.md](DEVELOPMENT.md)。

### 首次贡献

刚接触 CUBRID？可按希望参与的方向选择仓库：

- 文档和可运行示例：[cubrid-cookbook-python](https://github.com/cubrid-lab/cubrid-cookbook-python)
- 纯 Python 驱动修复：[pycubrid](https://github.com/cubrid-lab/pycubrid)
- SQLAlchemy 方言修复：[sqlalchemy-cubrid](https://github.com/cubrid-lab/sqlalchemy-cubrid)
- CUBRID MCP 服务器贡献：[cubrid-mcp-server](https://github.com/cubrid-lab/cubrid-mcp-server) —— 用于查看 CUBRID schema 并执行只读查询的 MCP 服务器，可从未认领的 [good first issues](https://github.com/cubrid-lab/cubrid-mcp-server/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22+no%3Aassignee) 开始。

大多数入门 issue 可以使用 CONTRIBUTING.md 中的离线检查进行开发和测试，无需 Docker 或 CUBRID 服务器。真实 CUBRID 验证可由 CI 和维护者完成。

浏览本仓库开放的 [`good first issue`](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22+no%3Aassignee) 任务。

## 获取帮助

请先阅读[首次连接教程](https://cubrid-lab.github.io/sqlalchemy-cubrid/QUICKSTART/)和[故障排除指南](https://cubrid-lab.github.io/sqlalchemy-cubrid/TROUBLESHOOTING/)。使用问题可在 [GitHub Discussions](https://github.com/cubrid-lab/sqlalchemy-cubrid/discussions) 提问；可复现的缺陷请使用[错误报告模板](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/new?template=bug_report.yml)。所有报告渠道见 [SUPPORT.md](https://github.com/cubrid-lab/sqlalchemy-cubrid/blob/main/SUPPORT.md)。安全漏洞应私下报告（参见下一节），不要发布到公开 issue。

## 安全

请通过 GitHub 私密漏洞报告（private vulnerability reporting）报告漏洞（备用方式为电子邮件）-- 详见 [SECURITY.md](https://github.com/cubrid-lab/sqlalchemy-cubrid/blob/main/SECURITY.md)。请勿就安全问题创建公开 issue。

## 免责声明

> 本项目属于 [CUBRID Lab](https://github.com/cubrid-lab)，是面向 CUBRID 开发工具的独立开源项目，与 CUBRID Corporation 或官方 CUBRID 项目没有隶属关系，也未获得其赞助或背书。

## 许可证

MIT -- 参见 [LICENSE](https://github.com/cubrid-lab/sqlalchemy-cubrid/blob/main/LICENSE)。
