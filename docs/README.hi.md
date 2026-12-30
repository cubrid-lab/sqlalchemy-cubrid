<!-- CUBRID-LAB-ICON:START -->
<p align="center">
  <a href="https://github.com/cubrid-lab/brand"><img src="https://raw.githubusercontent.com/cubrid-lab/brand/e55990a6a0b2c3b0d133985951d41e42b62a8588/dist/icons/sqlalchemy-cubrid.svg" alt="sqlalchemy-cubrid icon (CUBRID Lab brand repository)" width="120"></a>
</p>
<!-- CUBRID-LAB-ICON:END -->

# sqlalchemy-cubrid

> 🌐 Community translation of [README.md](https://github.com/cubrid-lab/sqlalchemy-cubrid/blob/main/README.md) — English is canonical; this translation may lag behind the original. The `translation-sync` CI check flags drift, and maintainers open resync PRs.

**CUBRID डेटाबेस के लिए SQLAlchemy 2.0–2.1 dialect** — SQLAlchemy और CUBRID-विशिष्ट types के लिए Python ORM, schema reflection, Alembic migrations, और type mapping प्रदान करता है।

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

> **स्थिति: Production/Stable** — CUBRID 10.2–11.4 और SQLAlchemy 2.0–2.1 के लिए स्थिर रूप से रखरखाव किया गया dialect। सामान्य PR पर ऑफ़लाइन CI चलता है; अधिक जोखिम वाले बदलावों के लिए लाइव DB इंटीग्रेशन परीक्षण जोड़े जाते हैं।

## यहाँ से शुरू करें

CUBRID एक **अलग डेटाबेस सर्वर** है: `sqlalchemy-cubrid` या `pycubrid`
इंस्टॉल करने से सर्वर इंस्टॉल नहीं होता और न कोई डेटाबेस बनता है।
पहली बार उपयोग करने वालों के लिए
[SQLAlchemy से CUBRID का पहला कनेक्शन](QUICKSTART.md) (अंग्रेज़ी) उपलब्ध है।
इसमें पहले से चल रहे CUBRID सर्वर या लोकल Docker लैब की तैयारी,
अनुशंसित `sqlalchemy-cubrid[pycubrid]` ड्राइवर से पहली क्वेरी और पहली
पंक्ति सेव करने का तरीका बताया गया है। इसके बाद नीचे दिए गए संदर्भ उदाहरण देखें।

## sqlalchemy-cubrid क्यों?

CUBRID एक उच्च-प्रदर्शन ओपन-सोर्स रिलेशनल डेटाबेस है, जिसका उपयोग कोरियाई सार्वजनिक
क्षेत्र और एंटरप्राइज़ अनुप्रयोगों में व्यापक रूप से किया जाता है। अब तक ऐसा कोई
सक्रिय रूप से maintained SQLAlchemy dialect नहीं था जो आधुनिक 2.0–2.1 API को सपोर्ट करे।

**sqlalchemy-cubrid** इस कमी को पूरा करता है:

- **statement caching** और **PEP 561 typing** के साथ पूर्ण SQLAlchemy 2.0–2.1 dialect
- **विस्तृत ऑफ़लाइन टेस्ट सुइट** — इन्हें चलाने के लिए डेटाबेस की आवश्यकता नहीं; CI `offline-tests` जॉब में न्यूनतम 95% लाइन कवरेज सुनिश्चित करता है (`--cov-fail-under=95`)
- **Concurrency stress tests** — `QueuePool` sync threaded + `asyncio.gather` workloads को live CUBRID पर validate किया गया है
- **SQLAlchemy 2.1 compat shim** — private API access को `_compat.py` में wrap किया गया है (SQLAlchemy `>=2.0.53,<2.2` का समर्थन)
- **Python 3.11 -- 3.15** पर **4 CUBRID versions** (10.2, 11.0, 11.2, 11.4) के खिलाफ टेस्ट किया गया
- CUBRID-विशिष्ट DML constructs: `ON DUPLICATE KEY UPDATE`, `MERGE`, `REPLACE INTO`
- Alembic migration support box से बाहर उपलब्ध
- **तीन driver options** — C-extension (`cubrid://`), pure Python (`cubrid+pycubrid://`), या async pure Python (`cubrid+aiopycubrid://`)

## समर्थन स्थिति (Support Status)

- **स्थिति**: Production/Stable [![PyPI version](https://img.shields.io/pypi/v/sqlalchemy-cubrid)](https://pypi.org/project/sqlalchemy-cubrid)
- समर्थित मैट्रिक्स: SQLAlchemy `>=2.0.53,<2.2`, CUBRID `10.2`, `11.0`, `11.2`, `11.4`, Python `3.11`–`3.15`
- सामान्य PR एक Ubuntu/Python 3.12 लेन पर 95% कवरेज फ़्लोर के साथ पूरा ऑफ़लाइन सुइट चलाते हैं; अधिक जोखिम वाले बदलाव Python 3.14/CUBRID 11.4 लाइव इंटीग्रेशन जोड़ते हैं। Main/साप्ताहिक रन Python 3.11/CUBRID 10.2 जोड़ते हैं और सबसे पुराने व सबसे नए समर्थित Python (3.11, 3.15) पर ऑफ़लाइन सुइट चलाते हैं। पूर्ण समर्थित इंटीग्रेशन मैट्रिक्स मैनुअल और रिलीज़-गेटेड है। देखें: [CI execution policy](https://github.com/cubrid-lab/sqlalchemy-cubrid/blob/main/docs/CI_POLICY.md) (अंग्रेज़ी में)।
- एक सलाहकारी (advisory) SQLAlchemy pre-release canary अपना रिज़ॉल्व किया गया संस्करण लॉग करता है; अकेले पास होना 2.2 beta संगतता सिद्ध नहीं करता (#778 देखें)।
- व्यवहार की सीमाओं और असमर्थित सुविधाओं के लिए अंग्रेज़ी README का [Known Limitations](https://github.com/cubrid-lab/sqlalchemy-cubrid/blob/main/README.md#known-limitations) अनुभाग देखें।

## आर्किटेक्चर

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

Broker, CAS और CCI path के लिए [पूर्ण communication architecture](ARCHITECTURE.md#end-to-end-communication-architecture) देखें (अंग्रेज़ी में)।

```mermaid
flowchart TD
    expr["SQL Expression"] --> compiler["CubridSQLCompiler"] --> sql["SQL String"]
```

## आवश्यकताएँ

- Python 3.11 या उससे नया संस्करण
- SQLAlchemy 2.0.53 – 2.1
- **अनुशंसित:** [pycubrid](https://github.com/cubrid-lab/pycubrid) (pure Python, sync/async; `cubrid+pycubrid://`)
- **वैकल्पिक:** CUBRIDdb C-extension (`cubrid://`), दो समर्थित इंस्टॉलेशन विकल्पों में से एक के साथ: `pip install "sqlalchemy-cubrid[cubriddb]"` (या `[cubrid]`) PyPI का `CUBRID-Python` 9.3.0 इंस्टॉल करता है, या इसे [cubrid-python v11.3.0.51](https://github.com/CUBRID/cubrid-python) स्रोत रिलीज़ से बनाएं, जिसका CI में परीक्षण होता है। PyPI 9.3.0 CI में नहीं चलता और इसकी ज्ञात सीमाएँ हैं ([driver मार्गदर्शन](DRIVER_COMPAT.md))।

## इंस्टॉलेशन

```bash
pip install sqlalchemy-cubrid
```

Pure Python driver के साथ (sync और async):

```bash
pip install "sqlalchemy-cubrid[pycubrid]"
```

`[pycubrid]` extra `cubrid+pycubrid://` और `cubrid+aiopycubrid://` दोनों को सपोर्ट
करता है और SQLAlchemy का `asyncio` extra (`greenlet`) शामिल करता है। संगत wheel
उपलब्ध न होने पर `greenlet` इंस्टॉल करने के लिए build tools आवश्यक हो सकते हैं।

Alembic support के साथ:

```bash
pip install "sqlalchemy-cubrid[alembic]"
```

## त्वरित शुरुआत

### Core (कनेक्शन-स्तर)

```python
from sqlalchemy import create_engine, text

engine = create_engine("cubrid+pycubrid://dba:password@localhost:33000/demodb")

with engine.connect() as conn:
    result = conn.execute(text("SELECT 1"))
    print(result.scalar())
```

### ORM (सेशन-स्तर)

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

#### PK प्राप्ति के साथ Async insert

CUBRID में `RETURNING` क्लॉज़ नहीं है। ORM inserts के लिए ट्रांज़ैक्शन ब्लॉक के भीतर `await session.flush()` कॉल करें: यह INSERT भेजता है और commit से पहले ही ऑब्जेक्ट पर auto-increment PK सेट कर देता है।

इसे `async_insert_id.py` के रूप में सेव करें और `python async_insert_id.py` चलाएँ। यह अपनी अलग टेबल `sqlalchemy_async_example_notes` बनाता है, एक पंक्ति जोड़ता है, नए सेशन से उसे वापस पढ़ता है, और अंत में टेबल को फिर से ड्रॉप कर देता है (त्रुटि या Ctrl+C की स्थिति में भी)। यदि इसी नाम की टेबल पहले से मौजूद है, तो यह पहले स्टेटमेंट पर रुक जाता है और उस टेबल को छुए बिना छोड़ देता है।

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

यह जनरेट की गई id और नए सेशन द्वारा पढ़ी गई पंक्ति प्रिंट करता है:

```text
Inserted id=1
Read back: saved from asyncio
```

## विशेषताएँ

- SQLAlchemy standard types और CUBRID-विशिष्ट types के लिए type mapping — numeric, string, date/time, bit, LOB, collection, और JSON types
- SQL compilation -- SELECT, JOIN, CAST, LIMIT/OFFSET, subqueries, CTEs, window functions
- DML extensions -- `ON DUPLICATE KEY UPDATE`, `MERGE`, `REPLACE INTO`, `FOR UPDATE`, `TRUNCATE`
- DDL support -- `COMMENT`, `IF NOT EXISTS` / `IF EXISTS`, `AUTO_INCREMENT`
- Schema reflection -- tables, views, columns, PKs, FKs, indexes, unique constraints, comments
- `CubridImpl` के जरिए Alembic migrations (dialect load होते ही अपने-आप register)
- तीन CUBRID MVCC isolation levels — `READ COMMITTED` (डिफ़ॉल्ट), `REPEATABLE READ`, `SERIALIZABLE`
- Async support — pycubrid.aio के जरिए `create_async_engine("cubrid+aiopycubrid://...")`

## ज्ञात सीमाएँ

- **`RETURNING` नहीं** — `INSERT/UPDATE/DELETE ... RETURNING` समर्थित नहीं है; `cursor.lastrowid` या `LAST_INSERT_ID()` का उपयोग करें
- **SQLAlchemy sequences समर्थित नहीं** — generated keys के लिए `AUTO_INCREMENT` उपयोग करें; server `SERIAL` और `SEQUENCE` collection अलग हैं
- **एक प्रभावी schema** — dialect केवल connection के default schema को reflect करता है, दूसरे owner के schema को नहीं
- **Uncommitted DDL schema locks रखता है** — CUBRID में DDL transactional है (`ROLLBACK` उसे undo करता है; उसे पहले commit सिर्फ client autocommit करता है, जिसे dialect बंद रखता है), इसलिए default रूप से पूरा Alembic upgrade एक transaction है (`transactional_ddl = True`) और commit होने तक छुई गई tables को lock रखता है; लंबे या बड़ी tables वाले migrations के लिए `transaction_per_migration=True` इस्तेमाल करें
- **केवल SQLAlchemy 2.0–2.1** — internal API dependencies के कारण `<2.2` पर pinned ([details](ARCHITECTURE.md))
- **Async के लिए pycubrid >= 1.8.0,<2.0 आवश्यक है** — `cubrid+aiopycubrid://` driver को वही async-capable pycubrid package line चाहिए जिसे यह परियोजना वर्तमान में सपोर्ट करती है

## दस्तावेज़ीकरण

| गाइड | विवरण |
|---|---|
| [कनेक्शन](CONNECTION.md) | कनेक्शन स्ट्रिंग, URL प्रारूप, driver setup, pool tuning |
| [टाइप मैपिंग](TYPES.md) | पूर्ण टाइप मैपिंग, CUBRID-विशिष्ट टाइप, collection types |
| [DML एक्सटेंशन](DML_EXTENSIONS.md) | ON DUPLICATE KEY UPDATE, MERGE, REPLACE INTO, query trace |
| [आइसोलेशन लेवल](ISOLATION_LEVELS.md) | तीन CUBRID MVCC isolation levels, configuration |
| [Alembic migrations](ALEMBIC.md) | setup, configuration, limitations, batch workarounds |
| [फ़ीचर सपोर्ट](FEATURE_SUPPORT.md) | MySQL, PostgreSQL, SQLite से तुलना |
| [ORM cookbook](ORM_COOKBOOK.md) | व्यावहारिक ORM उदाहरण, relationships, queries |
| [डेवलपमेंट](DEVELOPMENT.md) | dev setup, testing, Docker, coverage, CI/CD |
| [ड्राइवर अनुकूलता](DRIVER_COMPAT.md) | CUBRID-Python driver versions और ज्ञात समस्याएँ |
| [समस्या निवारण](TROUBLESHOOTING.md) | सामान्य समस्याएँ, error solutions, debugging techniques |
| [Async connection](CONNECTION.md#async-connection) | `cubrid+aiopycubrid://` के साथ async engine setup |

## अनुकूलता मैट्रिक्स

| घटक | समर्थित versions |
|---|---|
| Python | 3.11, 3.12, 3.13, 3.14, 3.15 |
| CUBRID | 10.2, 11.0, 11.2, 11.4 |
| SQLAlchemy | 2.0–2.1 |
| Alembic | >=1.7.2 |
| pycubrid (sync) | >=1.8.0,<2.0 |
| pycubrid (async) | >=1.8.0,<2.0 |

## FAQ

### मैं SQLAlchemy के साथ CUBRID से कैसे कनेक्ट करूँ?

```python
from sqlalchemy import create_engine
engine = create_engine("cubrid+pycubrid://dba:password@localhost:33000/demodb")
```

Pure Python driver के लिए (CUBRID native libraries की आवश्यकता नहीं): `create_engine("cubrid+pycubrid://dba@localhost:33000/demodb")`। `[pycubrid]` extra की `greenlet` dependency के लिए compatible wheel उपलब्ध न होने पर build tools आवश्यक हो सकते हैं।

### क्या sqlalchemy-cubrid SQLAlchemy 2.0–2.1 को सपोर्ट करता है?

हाँ। sqlalchemy-cubrid, SQLAlchemy 2.0–2.1 के लिए बनाया गया है और `Session.execute()`, typed `Mapped[]` columns, और statement caching सहित 2.0-style API को सपोर्ट करता है।

### क्या sqlalchemy-cubrid Alembic migrations को सपोर्ट करता है?

हाँ। `pip install "sqlalchemy-cubrid[alembic]"` के साथ इंस्टॉल करें। CUBRID migration implementation dialect load होते ही खुद register हो जाता है, इसलिए synchronous URLs के साथ default `env.py` बिना बदलाव के काम करता है; `cubrid+aiopycubrid://` के लिए Alembic का async template (`alembic init -t async`) इस्तेमाल करें। CUBRID में DDL transactional है, इसलिए default रूप से fail हुआ `alembic upgrade` version bump समेत पूरा rollback होता है; लंबे या बड़ी tables वाले migrations में हर revision के बाद commit करने के लिए `transaction_per_migration=True` सेट करें।

### कौन-से Python versions समर्थित हैं?

Python 3.11, 3.12, 3.13, 3.14, और 3.15 (मानक GIL बिल्ड)।

### क्या CUBRID RETURNING clauses को सपोर्ट करता है?

नहीं। CUBRID `INSERT ... RETURNING` या `UPDATE ... RETURNING` को सपोर्ट नहीं करता। इसके बजाय `cursor.lastrowid` या `SELECT LAST_INSERT_ID()` का उपयोग करें।

### मैं CUBRID के साथ ON DUPLICATE KEY UPDATE कैसे उपयोग करूँ?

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

### `cubrid://` और `cubrid+pycubrid://` में क्या अंतर है?

`cubrid://` C-extension driver (CUBRIDdb) का उपयोग करता है जिसे compilation की आवश्यकता होती है। `cubrid+pycubrid://` pure Python driver का उपयोग करता है जिसे CUBRID native libraries की आवश्यकता नहीं है। `[pycubrid]` extra में `greenlet` शामिल है; compatible wheel उपलब्ध न होने पर build tools आवश्यक हो सकते हैं। `cubrid+aiopycubrid://` pure Python driver के async variant का उपयोग करता है, जो `create_async_engine` और `AsyncSession` के साथ काम करता है।

### क्या sqlalchemy-cubrid async को सपोर्ट करता है?

हाँ। pycubrid async driver के साथ `create_async_engine("cubrid+aiopycubrid://...")` का उपयोग करें। `pycubrid>=1.8.0,<2.0` आवश्यक है। दोनों pycubrid dialects अब `pool_pre_ping` के लिए native `Connection.ping(False)` / `AsyncConnection.ping(False)` का उपयोग करते हैं, और सभी Core व ORM features `AsyncSession` के साथ काम करते हैं।


## संबंधित परियोजनाएँ

- [pycubrid](https://github.com/cubrid-lab/pycubrid) — CUBRID के लिए शुद्ध Python DB-API 2.0 ड्राइवर
- [cubrid-cookbook-python](https://github.com/cubrid-lab/cubrid-cookbook-python) — CUBRID के लिए production-ready Python उदाहरण

## रोडमैप

इस परियोजना की दिशा और अगले milestones के लिए [`ROADMAP.md`](https://github.com/cubrid-lab/sqlalchemy-cubrid/blob/main/ROADMAP.md) देखें।


## योगदान

दिशानिर्देशों के लिए [CONTRIBUTING.md](https://github.com/cubrid-lab/sqlalchemy-cubrid/blob/main/CONTRIBUTING.md) और development setup के लिए [docs/DEVELOPMENT.md](DEVELOPMENT.md) देखें।

## सुरक्षा

कमज़ोरियों की रिपोर्ट GitHub की निजी vulnerability reporting के माध्यम से करें (वैकल्पिक रूप से ईमेल) -- विवरण के लिए [SECURITY.md](https://github.com/cubrid-lab/sqlalchemy-cubrid/blob/main/SECURITY.md) देखें। सुरक्षा चिंताओं के लिए सार्वजनिक issues न खोलें।

## लाइसेंस

MIT -- [LICENSE](https://github.com/cubrid-lab/sqlalchemy-cubrid/blob/main/LICENSE) देखें.
