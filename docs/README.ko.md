<!-- CUBRID-LAB-ICON:START -->
<p align="center">
  <a href="https://github.com/cubrid-lab/brand"><img src="https://raw.githubusercontent.com/cubrid-lab/brand/e55990a6a0b2c3b0d133985951d41e42b62a8588/dist/icons/sqlalchemy-cubrid.svg" alt="sqlalchemy-cubrid icon (CUBRID Lab brand repository)" width="120"></a>
</p>
<!-- CUBRID-LAB-ICON:END -->

# sqlalchemy-cubrid

> 🌐 Translated from [README.md](https://github.com/cubrid-lab/sqlalchemy-cubrid/blob/main/README.md) — 한국어 README 번역 동기화는 **필수**입니다: README.md가 바뀌면 같은 PR에서 이 파일도 업데이트하세요 (`translation-sync` CI 검사, 예외는 유지보수자가 승인한 `translations-deferred` 라벨과 후속 작업 기록이 필요). English is canonical.

**CUBRID 데이터베이스를 위한 SQLAlchemy 2.0–2.1 방언** — SQLAlchemy 및 CUBRID 전용 타입을 위한 Python ORM, 스키마 리플렉션, Alembic 마이그레이션, 타입 매핑을 제공합니다.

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

[![2026 Open Source Developer Contest - Bronze Award](https://img.shields.io/badge/2026_Open_Source_Developer_Contest-Bronze_Award-93602F?style=flat)](https://www.oss.kr/pages/10/4716)

2026 오픈소스 개발자대회에서 동상(큐브리드 대표상)을 수상한 CUBRID Lab Python 생태계의 구성 프로젝트입니다.

---

> **상태: Production/Stable** — CUBRID 10.2–11.4 및 SQLAlchemy 2.0–2.1을 지원하는 유지보수 다이얼렉트입니다. 일반 PR은 오프라인 CI를 실행하며, 고위험 변경은 라이브 DB 통합 검사를 추가합니다.

## 여기서 시작하세요

sqlalchemy-cubrid는 SQLAlchemy가 CUBRID 데이터베이스와 함께 동작하게 해 줍니다. CUBRID 자체는
이미 실행 중이어야 하는 별도의 데이터베이스 서버이며, 이 패키지들을 설치해도 CUBRID가 설치되거나
데이터베이스가 만들어지지는 않습니다. CUBRID나 SQLAlchemy가 처음이라면
[SQLAlchemy로 CUBRID에 처음 연결하기](ko/QUICKSTART.md)를 따라 하세요. 이미 데이터베이스가 있을 때
준비할 값, Docker로 일회용 로컬 데이터베이스를 띄우는 방법을 설명하고, 권장 경로인
`sqlalchemy-cubrid[pycubrid]`로 첫 쿼리와 첫 행 저장까지 안내합니다. 이 페이지의 나머지는 첫
연결이 성공한 뒤 참고할 내용입니다.

## 왜 sqlalchemy-cubrid인가?

CUBRID는 고성능 오픈소스 관계형 데이터베이스로, 한국 공공기관 및 기업 환경에서
널리 사용되고 있습니다. 지금까지 최신 2.0–2.1 API를 지원하는 SQLAlchemy 방언은
활발히 유지보수되지 않았습니다.

**sqlalchemy-cubrid**는 이 공백을 메웁니다:

- **statement caching**과 **PEP 561 타입 지원**을 갖춘 완전한 SQLAlchemy 2.0–2.1 방언
- **방대한 오프라인 테스트 스위트** — 데이터베이스 없이도 실행 가능; CI가 `offline-tests` 작업에서 최소 95% 라인 커버리지를 강제합니다 (`--cov-fail-under=95`)
- **동시성 스트레스 테스트** — `QueuePool` 기반 동기 스레드 + `asyncio.gather` 워크로드를 실 CUBRID에서 검증
- **SQLAlchemy 2.1 대응 compat shim** — private API 접근을 `_compat.py`로 감쌌지만, 완전한 2.1 검증 전까지는 `<2.2`로 고정
- **Python 3.11 -- 3.15** 전반에서 **4개 CUBRID 버전**(10.2, 11.0, 11.2, 11.4) 테스트 완료
- CUBRID 전용 DML 구문: `ON DUPLICATE KEY UPDATE`, `MERGE`, `REPLACE INTO`
- Alembic 마이그레이션 기본 지원
- **세 가지 드라이버 옵션** — 권장 순수 Python(`cubrid+pycubrid://`), 비동기 순수 Python(`cubrid+aiopycubrid://`), CUBRIDdb C 확장(`cubrid://` / `cubrid+cubriddb://`)

## 아키텍처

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

Broker, CAS, CCI 경로는 [전체 통신 아키텍처](ko/ARCHITECTURE.md#종단-간-통신-아키텍처)에서 볼 수 있습니다.

CUBRID 데이터베이스 서버, CUBRIDdb GitHub 소스 태그, PyPI 패키지 릴리스와
실제 설치된 드라이버의 버전 번호는 서로 다릅니다.
[서버와 드라이버 버전 구분](ko/DRIVER_COMPAT.md#데이터베이스와-드라이버-버전-구분)을 참고하세요.

```mermaid
flowchart TD
    expr["SQL Expression"] --> compiler["CubridSQLCompiler"] --> sql["SQL String"]
```

## 요구 사항

**Python 3.10 지원 종료:** Python 3.10은 2026-10-01에 공식 지원이
종료됐습니다([PEP 619](https://peps.python.org/pep-0619/#310-lifespan)).
1.8.x와 1.9.x는 Python 3.10을 지원하며, 1.9.0에 사전 안내가 포함됐습니다.
1.10.0부터 패키지는 Python 3.11 이상을 요구하므로, Python 3.10의 `pip`은 계속
1.9.x를 설치합니다. 업그레이드하기 전에 Python을 업그레이드하고 가상 환경을
새로 만든 뒤 애플리케이션을 검증하세요.

- Python 3.11 이상
- SQLAlchemy 2.0.53 – 2.1
- [pycubrid](https://github.com/cubrid-lab/pycubrid) (순수 Python, 권장) **또는** PyPI(`CUBRID-Python` 9.3.0)에서 설치하거나 [cubrid-python](https://github.com/CUBRID/cubrid-python) v11.3.0.51 소스 릴리스에서 빌드한 공식 CUBRIDdb C 확장

## 설치

```bash
pip install sqlalchemy-cubrid
```

순수 Python 드라이버 사용 시(동기 및 비동기):

```bash
pip install "sqlalchemy-cubrid[pycubrid]"
```

`[pycubrid]` extra는 `cubrid+pycubrid://`와 `cubrid+aiopycubrid://`를 모두 지원하며,
SQLAlchemy의 `asyncio` extra(`greenlet`)를 포함합니다. 호환 wheel이 없으면
`greenlet` 설치에 빌드 도구가 필요할 수 있습니다.

Alembic 지원 포함:

```bash
pip install "sqlalchemy-cubrid[alembic]"
```

CUBRIDdb C 확장 드라이버(`cubrid://` URL, 명시적으로 선택하려면 `cubrid+cubriddb://`)를 쓰려면
지원되는 두 가지 설치 방법 중 하나를 고르세요:

```bash
pip install "sqlalchemy-cubrid[cubriddb]"   # PyPI CUBRID-Python 9.3.0 ([cubrid]도 동일)
```

또는 CI에서 테스트하는 [cubrid-python](https://github.com/CUBRID/cubrid-python) v11.3.0.51 소스
릴리스에서 CUBRIDdb를 빌드하세요. [소스에서 CUBRIDdb 빌드](ko/DRIVER_COMPAT.md#소스에서-cubriddb-빌드)를 참고하세요.

> **PyPI 9.3.0 드라이버에는 알려진 제약이 있습니다.** 필수 CI에 포함되지 않으며, CUBRID 11.4와
> Python 3.12에서 수동으로 실행하는 lane에서 통합 테스트 일부가 여전히 실패합니다. 드라이버는
> `bytes`를 바인딩할 수 없고, 제약 조건 위반을 `DatabaseError`로 내며, 바인딩 매개변수를 문자열로
> 보내 서버가 재귀 CTE와 `SET` 값에서 이를 거부합니다. 방언은 `BIGINT` 결과를 `int`로 변환하고
> 페이지 쿼리의 `LIMIT` 값을 SQL에 직접 씁니다. 첫 연결 시 11.3보다 오래된 CUBRIDdb를 발견하면
> 경고(`SAWarning`)를 냅니다.
> [알려진 제약](ko/DRIVER_COMPAT.md#pypi-cubrid-python-93x의-알려진-제약)을 참고하세요.
> 새 프로젝트에는 권장 순수 Python `[pycubrid]` 드라이버(`cubrid+pycubrid://` URL)를 사용하세요.

<img src="https://raw.githubusercontent.com/cubrid-lab/sqlalchemy-cubrid/main/docs/demo.gif" alt="sqlalchemy-cubrid 데모" width="100%"/>

## 빠른 시작

아래의 짧은 예제는 `demodb`라는 실행 중인 데이터베이스와 비밀번호가 `password`인 `dba` 계정을
가정합니다. URL을 여러분의 값으로 바꾸세요. [첫 연결 가이드](ko/QUICKSTART.md)는 대신 비밀번호가
없는 로컬 실습 데이터베이스 `testdb`를 사용합니다. ORM 예제는 `users` 테이블을 만들고,
비동기 삽입 예제는 자체 테이블을 만들었다가 지웁니다.

### Core (연결 수준)

```python
from sqlalchemy import create_engine, text

engine = create_engine("cubrid+pycubrid://dba:password@localhost:33000/demodb")

with engine.connect() as conn:
    result = conn.execute(text("SELECT 1"))
    print(result.scalar())
```

### ORM (세션 수준)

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

비동기 드라이버는 `cubrid+aiopycubrid://`입니다. 아래 두 예제는 완전한 프로그램입니다. 각각
지정한 이름으로 저장하고 `python`으로 실행하세요. 코드는 `asyncio.run(main())`이 시작하는
`async def main()` 안에서 실행됩니다. 일반 스크립트에서 함수 밖의 `await`나 `async with`는
`SyntaxError`입니다. 각 예제는 실행 중인 이벤트 루프 안에서 엔진을 만들고 항상
`engine.dispose()`를 await합니다.

다음을 `async_first_query.py`로 저장하고 `python async_first_query.py`로 실행하세요.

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

데이터베이스가 계산한 값 `2`를 출력합니다.

#### 비동기 삽입과 PK 조회

CUBRID에는 `RETURNING` 절이 없습니다. ORM 삽입에서는 트랜잭션 블록 안에서
`await session.flush()`를 호출하세요. INSERT를 보내고, 커밋 전에 객체의 자동 증가 PK를
채웁니다.

다음을 `async_insert_id.py`로 저장하고 `python async_insert_id.py`로 실행하세요. 이 예제는
자체 테이블 `sqlalchemy_async_example_notes`를 만들고, 행 하나를 삽입하고, 새 세션으로 다시
읽은 뒤 테이블을 지웁니다. 문장이 실패하거나 Ctrl+C로 중단해도 지웁니다. 같은 이름의 테이블이
이미 있으면 첫 문장에서 `Class dba.sqlalchemy_async_example_notes already exists`로 멈추고 그
테이블은 건드리지 않습니다.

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

생성된 id(데이터베이스와 실행마다 다를 수 있음)와 새 세션이 읽은 행을 출력합니다.

```text
Inserted id=1
Read back: saved from asyncio
```

테이블을 만든 뒤 지우기 전에 프로세스가 강제로 종료되면(예: `kill -9`) 테이블이 남고, 다음
실행은 `already exists`에서 멈춥니다. 테이블 주석 `created by the sqlalchemy-cubrid async README example`로
이 예제의 테이블임을 확인한 뒤 `DROP TABLE sqlalchemy_async_example_notes`로 지우세요.

Core 삽입에서 자동 증가 PK가 필요하면 문장 실행 후 `SELECT LAST_INSERT_ID()`를 실행하세요
([알려진 제한 사항](#알려진-제한-사항) 참고).

## 주요 기능

- SQLAlchemy 표준 타입과 CUBRID 전용 타입을 위한 타입 매핑 — 숫자, 문자열, 날짜/시간, 비트, LOB, 컬렉션, JSON 타입
- SQL 컴파일 -- SELECT, JOIN, CAST, LIMIT/OFFSET, 서브쿼리, CTE, 윈도우 함수
- DML 확장 -- `ON DUPLICATE KEY UPDATE`, `MERGE`, `REPLACE INTO`, `FOR UPDATE`, `TRUNCATE`
- DDL 지원 -- `COMMENT`, `IF NOT EXISTS` / `IF EXISTS`, `AUTO_INCREMENT`
- 스키마 리플렉션 -- 테이블, 뷰, 컬럼, PK, FK, 인덱스, 유니크 제약 조건, 코멘트
- `CubridImpl`을 통한 Alembic 마이그레이션 (방언 로드 시 자동 등록)
- CUBRID의 세 가지 MVCC 격리 수준 — `READ COMMITTED`(기본값), `REPEATABLE READ`, `SERIALIZABLE`
- Async 지원 — pycubrid.aio 기반 `create_async_engine("cubrid+aiopycubrid://...")`

## 알려진 제한 사항

- **`RETURNING` 미지원** — `INSERT/UPDATE/DELETE ... RETURNING`은 지원되지 않으며, 대신 `cursor.lastrowid` 또는 `LAST_INSERT_ID()`를 사용해야 합니다([생성된 기본 키](ko/TROUBLESHOOTING.md#autoincrement와-lastrowid))
- **SQLAlchemy 시퀀스 미지원** — 생성 키에는 `AUTO_INCREMENT`를 사용합니다. 서버 `SERIAL`과 `SEQUENCE` 컬렉션은 별개입니다([예제](ko/TROUBLESHOOTING.md#시퀀스-없음--auto_increment-사용))
- **유효 스키마 하나** — 방언은 연결의 기본 스키마만 리플렉션하며 다른 소유자의 스키마는 지원하지 않습니다
- **커밋되지 않은 DDL은 스키마 잠금을 유지** — CUBRID의 DDL은 트랜잭션으로 처리되므로(`ROLLBACK`이 되돌리며, 먼저 커밋하는 것은 방언이 끄는 클라이언트 자동 커밋뿐) 기본적으로 Alembic 업그레이드 전체가 하나의 트랜잭션(`transactional_ddl = True`)이고, 커밋할 때까지 건드린 테이블을 잠급니다. 긴 마이그레이션이나 큰 테이블에는 `transaction_per_migration=True`를 사용하세요([Alembic 가이드](ko/ALEMBIC.md#트랜잭션-ddl))
- **SQLAlchemy 2.0–2.1만 지원** — 공식 지원 범위는 `<2.2`입니다. 2.2 호환성 shim이 존재하더라도, 권고용 프리릴리스 카나리가 실제 공개된 2.2 베타를 설치·검증했다는 증거는 아직 없습니다([#778](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/778), [자세한 내용](ARCHITECTURE.md)).
- **Async는 pycubrid >= 1.8.0,<2.0 필요** — `cubrid+aiopycubrid://` 드라이버는 현재 이 프로젝트가 지원하는 async 가능 pycubrid 패키지 라인이 필요합니다

## 문서

| 가이드 | 설명 |
|---|---|
| [첫 연결](ko/QUICKSTART.md) | 여기서 시작: 데이터베이스 준비, 첫 쿼리, 첫 행 저장, 첫 연결 문제 |
| [연결](CONNECTION.md) | 연결 문자열, URL 형식, 드라이버 설정, 풀 튜닝 |
| [타입 매핑](TYPES.md) | 전체 타입 매핑, CUBRID 전용 타입, 컬렉션 타입 |
| [DML 확장](DML_EXTENSIONS.md) | ON DUPLICATE KEY UPDATE, MERGE, REPLACE INTO, 쿼리 추적 |
| [격리 수준](ISOLATION_LEVELS.md) | CUBRID의 세 가지 MVCC 격리 수준, 설정 |
| [Alembic 마이그레이션](ALEMBIC.md) | 설정, 구성, 제한 사항, 배치 우회 방법 |
| [기능 지원](FEATURE_SUPPORT.md) | MySQL, PostgreSQL, SQLite와의 비교 |
| [ORM 활용 가이드](ORM_COOKBOOK.md) | 실용적인 ORM 예제, 관계, 쿼리 |
| [개발 가이드](DEVELOPMENT.md) | 개발 환경 설정, 테스트, Docker, 커버리지, CI/CD |
| [드라이버 호환성](DRIVER_COMPAT.md) | CUBRID-Python 드라이버 버전 및 알려진 이슈 |
| [문제 해결](TROUBLESHOOTING.md) | 일반적인 문제, 오류 해결, 디버깅 기법 |
| [비동기 연결](CONNECTION.md#async-connection) | `cubrid+aiopycubrid://`를 사용하는 async 엔진 설정 |

## 호환성 매트릭스

| 구성 요소 | 지원 버전 |
|---|---|
| Python | 3.11, 3.12, 3.13, 3.14, 3.15 |
| CUBRID | 10.2, 11.0, 11.2, 11.4 |
| SQLAlchemy | 2.0–2.1 |
| Alembic | >=1.7.2 |
| pycubrid (sync) | >=1.8.0,<2.0 |
| pycubrid (async) | >=1.8.0,<2.0 |

## FAQ

### SQLAlchemy로 CUBRID에 어떻게 연결하나요?

```python
from sqlalchemy import create_engine
engine = create_engine("cubrid+pycubrid://dba:password@localhost:33000/demodb")
```

순수 Python 드라이버(CUBRID 네이티브 라이브러리 불필요)를 쓰려면: `create_engine("cubrid+pycubrid://dba@localhost:33000/demodb")`. `[pycubrid]` extra의 `greenlet`은 호환 wheel이 없으면 빌드 도구가 필요할 수 있습니다.

### sqlalchemy-cubrid는 SQLAlchemy 2.0–2.1을 지원하나요?

예. sqlalchemy-cubrid는 SQLAlchemy 2.0–2.1용으로 만들어졌으며, `Session.execute()`, 타입이 지정된 `Mapped[]` 컬럼, statement caching을 포함한 2.0 스타일 API를 지원합니다.

### sqlalchemy-cubrid는 Alembic 마이그레이션을 지원하나요?

예. `pip install "sqlalchemy-cubrid[alembic]"`로 설치하세요. CUBRID 마이그레이션 구현은 방언이 로드될 때 스스로 등록되므로 동기 URL에서는 기본 `env.py`를 수정 없이 사용할 수 있습니다. `cubrid+aiopycubrid://`에는 Alembic의 async 템플릿(`alembic init -t async`)을 사용하세요. CUBRID의 DDL은 트랜잭션으로 처리되므로 기본적으로 실패한 `alembic upgrade`는 버전 갱신까지 포함해 통째로 롤백됩니다. 긴 마이그레이션이나 큰 테이블에는 `transaction_per_migration=True`로 리비전마다 커밋하세요.

### 어떤 Python 버전을 지원하나요?

Python 3.11, 3.12, 3.13, 3.14, 3.15(표준 GIL 빌드)를 지원합니다.

### CUBRID는 RETURNING 절을 지원하나요?

아니요. CUBRID는 `INSERT ... RETURNING` 또는 `UPDATE ... RETURNING`을 지원하지 않습니다. 대신 `cursor.lastrowid` 또는 `SELECT LAST_INSERT_ID()`를 사용하세요.

### CUBRID에서 ON DUPLICATE KEY UPDATE는 어떻게 사용하나요?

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

### `cubrid://`와 `cubrid+pycubrid://`의 차이는 무엇인가요?

`cubrid://`는 컴파일이 필요한 C 확장 드라이버(CUBRIDdb)를 사용합니다. `cubrid+pycubrid://`는 CUBRID 네이티브 라이브러리가 필요 없는 순수 Python 드라이버를 사용합니다. `[pycubrid]` extra는 `greenlet`을 포함하므로 호환 wheel이 없으면 빌드 도구가 필요할 수 있습니다. `cubrid+aiopycubrid://`는 `create_async_engine` 및 `AsyncSession`과 함께 사용하는 순수 Python 드라이버의 비동기 변형입니다.

### sqlalchemy-cubrid는 async를 지원하나요?

예. pycubrid async 드라이버와 함께 `create_async_engine("cubrid+aiopycubrid://...")`를 사용하세요. `pycubrid>=1.8.0,<2.0`이 필요합니다. 두 pycubrid 방언 모두 `pool_pre_ping`에서 네이티브 `Connection.ping(False)` / `AsyncConnection.ping(False)`를 사용하며, Core와 ORM 기능 모두 `AsyncSession`에서 동작합니다.


## 관련 프로젝트

- [pycubrid](https://github.com/cubrid-lab/pycubrid) — CUBRID용 순수 Python DB-API 2.0 드라이버
- [cubrid-cookbook-python](https://github.com/cubrid-lab/cubrid-cookbook-python) — CUBRID를 위한 프로덕션용 Python 예제

## 로드맵

이 프로젝트의 방향과 다음 마일스톤은 [`ROADMAP.md`](https://github.com/cubrid-lab/sqlalchemy-cubrid/blob/main/ROADMAP.md)를 참고하세요.


## 기여하기

가이드라인은 [한국어 기여 안내](CONTRIBUTING.ko.md)와 [영어 원문](https://github.com/cubrid-lab/sqlalchemy-cubrid/blob/main/CONTRIBUTING.md), 개발 환경 설정은 [docs/DEVELOPMENT.md](DEVELOPMENT.md)를 참고하세요.

### 첫 기여

CUBRID가 처음이신가요? 작업하려는 내용에 맞는 저장소를 선택하세요:

- 문서와 실행 가능한 예제: [cubrid-cookbook-python](https://github.com/cubrid-lab/cubrid-cookbook-python)
- 순수 Python 드라이버 수정: [pycubrid](https://github.com/cubrid-lab/pycubrid)
- SQLAlchemy 방언 수정: [sqlalchemy-cubrid](https://github.com/cubrid-lab/sqlalchemy-cubrid)
- CUBRID MCP 서버 기여: [cubrid-mcp-server](https://github.com/cubrid-lab/cubrid-mcp-server) — CUBRID 스키마를 살펴보고 읽기 전용 쿼리를 실행하는 MCP 서버입니다. 열려 있는 [good first issue](https://github.com/cubrid-lab/cubrid-mcp-server/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22+no%3Aassignee)부터 시작하세요.

대부분의 첫 이슈는 CONTRIBUTING.md의 오프라인 검사만으로 개발하고 테스트할 수 있습니다 — Docker나 CUBRID 서버가 필요 없습니다. 실제 CUBRID 검증은 CI와 메인테이너가 완료할 수 있습니다.

열려 있는 [`good first issue`](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22+no%3Aassignee) 작업을 둘러보세요.

## 도움받기

먼저 [첫 연결 가이드](https://cubrid-lab.github.io/sqlalchemy-cubrid/QUICKSTART/)와
[문제 해결 안내](https://cubrid-lab.github.io/sqlalchemy-cubrid/TROUBLESHOOTING/)를
확인하세요. 사용법 질문은
[GitHub Discussions](https://github.com/cubrid-lab/sqlalchemy-cubrid/discussions)에,
재현 가능한 버그는 [버그 신고 양식](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/new?template=bug_report.yml)에
남겨 주세요. 전체 안내는 [SUPPORT.md](https://github.com/cubrid-lab/sqlalchemy-cubrid/blob/main/SUPPORT.md)를
참고하세요. 보안 취약점은 공개 이슈가 아닌 비공개 채널로 제보해야 합니다.

## 보안

취약점은 GitHub의 비공개 취약점 제보(private vulnerability reporting)로 제보해 주세요(대체 수단은 이메일) -- 자세한 내용은 [SECURITY.md](https://github.com/cubrid-lab/sqlalchemy-cubrid/blob/main/SECURITY.md)를 참고하세요. 보안 관련 사항은 공개 이슈로 등록하지 마세요.

## 라이선스

MIT -- [LICENSE](https://github.com/cubrid-lab/sqlalchemy-cubrid/blob/main/LICENSE) 참조.

## PR 검증 범위

일반 PR은 Ubuntu/Python 3.12 한 레인에서 95% 커버리지 기준의 전체 오프라인 스위트를
실행하고, 고위험 변경은 최신 CUBRID 통합 검사를 추가합니다. 전체 매트릭스는 릴리즈와 수동 실행에 유지합니다.
[CI 실행 정책](ko/CI_POLICY.md)을 참고하세요.
