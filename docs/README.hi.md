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

[![2026 Open Source Developer Contest - Bronze Award](https://img.shields.io/badge/2026_Open_Source_Developer_Contest-Bronze_Award-93602F?style=flat)](https://www.oss.kr/pages/10/4716)

यह परियोजना CUBRID Lab Python इकोसिस्टम का हिस्सा है, जिसे कोरिया की 2026 Open Source Developer Contest में Bronze Award से सम्मानित किया गया।

---

> **स्थिति: Production/Stable** — `sqlalchemy-cubrid` CUBRID के लिए रखरखाव किया जाने वाला SQLAlchemy dialect है, जो SQLAlchemy 2.0–2.1 और CUBRID 10.2–11.4 को सपोर्ट करता है।
> **नोट:** 1.0.0 से पहले के संस्करणों में असंगत नंबरिंग (0.x, 2.x) थी। आधिकारिक संस्करण इतिहास 1.0.0 से शुरू होता है।

## यहाँ से शुरू करें

`sqlalchemy-cubrid` की मदद से SQLAlchemy किसी CUBRID डेटाबेस के साथ काम करता है। CUBRID
एक अलग डेटाबेस सर्वर है जो पहले से चल रहा होना चाहिए; इन पैकेजों को इंस्टॉल करने से न तो
CUBRID इंस्टॉल होता है और न ही कोई डेटाबेस बनता है। CUBRID या SQLAlchemy के लिए नए हैं?
[SQLAlchemy से CUBRID का पहला कनेक्शन](QUICKSTART.md) (अंग्रेज़ी) पढ़ें: इसमें बताया गया
है कि पहले से मौजूद डेटाबेस के लिए क्या तैयार करना है, Docker से एक अस्थायी लोकल डेटाबेस कैसे
चलाना है, और अनुशंसित `sqlalchemy-cubrid[pycubrid]` पथ से पहली क्वेरी और पहली सेव की गई
पंक्ति तक कैसे पहुँचना है। इस पृष्ठ का बाकी हिस्सा उस पहले कनेक्शन के बाद के संदर्भ के लिए है।

## sqlalchemy-cubrid क्यों?

CUBRID एक उच्च-प्रदर्शन ओपन-सोर्स रिलेशनल डेटाबेस है, जिसका उपयोग कोरियाई सार्वजनिक
क्षेत्र और एंटरप्राइज़ अनुप्रयोगों में व्यापक रूप से किया जाता है। अब तक ऐसा कोई
सक्रिय रूप से maintained SQLAlchemy dialect नहीं था जो आधुनिक 2.0–2.1 API को सपोर्ट करे।

**sqlalchemy-cubrid** इस कमी को पूरा करता है:

- **statement caching** और **PEP 561 typing** के साथ पूर्ण SQLAlchemy 2.0–2.1 dialect
- **विस्तृत ऑफ़लाइन टेस्ट सुइट** — इन्हें चलाने के लिए डेटाबेस की आवश्यकता नहीं; CI `offline-tests` जॉब में न्यूनतम 95% लाइन कवरेज सुनिश्चित करता है (`--cov-fail-under=95`, [ऊपर CI बैज देखें](https://github.com/cubrid-lab/sqlalchemy-cubrid/actions/workflows/ci.yml))
- **Concurrency stress tests** — `QueuePool` sync threaded + `asyncio.gather` workloads को live CUBRID पर validate किया गया है
- **SQLAlchemy 2.1-ready compat shim** — private API access को `_compat.py` में wrap किया गया है; dependency range `>=2.0.53,<2.2` है, जो SA 2.0 और 2.1 दोनों को कवर करता है
- **Python 3.11 -- 3.15** पर **4 CUBRID versions** (10.2, 11.0, 11.2, 11.4) के खिलाफ टेस्ट किया गया
- CUBRID-विशिष्ट DML constructs: `ON DUPLICATE KEY UPDATE`, `MERGE`, `REPLACE INTO`
- Alembic migration support सीधे उपलब्ध
- **तीन driver options** — pure Python (`cubrid+pycubrid://`, अनुशंसित), async pure Python (`cubrid+aiopycubrid://`), या CUBRIDdb C-extension driver (`cubrid://` / `cubrid+cubriddb://`)

## समर्थन स्थिति

- **स्थिति**: Production/Stable [![PyPI version](https://img.shields.io/pypi/v/sqlalchemy-cubrid)](https://pypi.org/project/sqlalchemy-cubrid)
- समर्थित मैट्रिक्स: SQLAlchemy `>=2.0.53,<2.2`, CUBRID `10.2`, `11.0`, `11.2`, `11.4`, Python `3.11`–`3.15`
- सामान्य PR एक Ubuntu/Python 3.12 लेन पर 95% कवरेज सीमा के साथ पूरा ऑफ़लाइन सुइट चलाते हैं; उच्च-जोखिम वाले बदलाव Python 3.14/CUBRID 11.4 लाइव इंटीग्रेशन जोड़ते हैं। Main और बदलाव वाले साप्ताहिक रन Python 3.11/CUBRID 10.2 जोड़ते हैं और सबसे पुराने तथा सबसे नए समर्थित Python (3.11, 3.15) पर ऑफ़लाइन सुइट चलाते हैं। पूरा समर्थित इंटीग्रेशन मैट्रिक्स मैनुअल और रिलीज़-गेट पर चलता है। [CI निष्पादन नीति](CI_POLICY.md) (अंग्रेज़ी) देखें।
- सलाहकार SQLAlchemy pre-release canary अपना हल किया गया संस्करण लॉग करता है; अकेला एक पास रन 2.2 beta अनुकूलता को सिद्ध नहीं करता ([#778](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/778) देखें)।
- व्यवहार की सीमाओं और असमर्थित सुविधाओं के लिए [ज्ञात सीमाएँ](#known-limitations) देखें।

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

Broker, CAS और CCI path के लिए [पूर्ण communication architecture](ARCHITECTURE.md#end-to-end-communication-architecture) (अंग्रेज़ी) देखें।

CUBRID डेटाबेस सर्वर संस्करण, CUBRIDdb GitHub स्रोत टैग, PyPI पैकेज रिलीज़ और इंस्टॉल
किए गए ड्राइवर संस्करण अलग-अलग पहचानकर्ता हैं। [सर्वर और ड्राइवर संस्करण शब्दावली](DRIVER_COMPAT.md#server-driver-and-distribution-versions)
(अंग्रेज़ी) देखें।

```mermaid
flowchart TD
    expr["SQL Expression"] --> compiler["CubridSQLCompiler"] --> sql["SQL String"]
```

## आवश्यकताएँ

**Python 3.10 समर्थन समाप्ति:** Python 3.10 का अपस्ट्रीम जीवनकाल 2026-10-01 को समाप्त हो
गया ([PEP 619](https://peps.python.org/pep-0619/#310-lifespan))। 1.8.x और 1.9.x श्रृंखलाएँ
Python 3.10 को सपोर्ट करती हैं; 1.9.0 में अग्रिम सूचना दी गई थी। 1.10.0 से पैकेज को Python 3.11
या नया संस्करण चाहिए, इसलिए Python 3.10 पर `pip` 1.9.x इंस्टॉल करता रहेगा। अपग्रेड करने से पहले
अपना इंटरप्रेटर अपग्रेड करें, वर्चुअल एनवायरनमेंट दोबारा बनाएँ और अपने अनुप्रयोग की जाँच करें।

- Python 3.11 या उससे नया संस्करण
- SQLAlchemy 2.0.53 – 2.1
- [pycubrid](https://github.com/cubrid-lab/pycubrid) (pure Python, अनुशंसित) **या** आधिकारिक CUBRIDdb C extension, जो PyPI (`CUBRID-Python` 9.3.0) से इंस्टॉल किया जाता है या [cubrid-python](https://github.com/CUBRID/cubrid-python) v11.3.0.51 स्रोत रिलीज़ से बनाया जाता है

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

CUBRIDdb C-extension driver (मूल `cubrid://` URL, या स्पष्ट चयन के लिए
`cubrid+cubriddb://`) के लिए दो समर्थित इंस्टॉलेशन विकल्पों में से एक चुनें:

```bash
pip install "sqlalchemy-cubrid[cubriddb]"   # PyPI CUBRID-Python 9.3.0 (also [cubrid])
```

या [cubrid-python](https://github.com/CUBRID/cubrid-python) v11.3.0.51 स्रोत रिलीज़ से
CUBRIDdb बनाएँ, जिसका CI में परीक्षण होता है; [स्रोत से CUBRIDdb बनाना](DRIVER_COMPAT.md#building-cubriddb-from-source)
(अंग्रेज़ी) देखें।

> **PyPI 9.3.0 driver की ज्ञात सीमाएँ हैं।** यह आवश्यक CI का हिस्सा नहीं है, और CUBRID 11.4
> तथा Python 3.12 पर मैनुअल रूप से चलाया गया लेन इंटीग्रेशन सुइट के एक हिस्से में अभी भी विफल होता
> है: यह driver `bytes` को bind नहीं कर सकता, constraint violations को `DatabaseError` के रूप में
> उठाता है, और bound parameters को strings के रूप में भेजता है, जिन्हें सर्वर recursive CTEs और
> `SET` मानों में अस्वीकार कर देता है। यह dialect इसके `BIGINT` परिणामों को `int` में बदलता है और
> paged `LIMIT` मानों को सीधे SQL में लिखता है। पहले कनेक्शन पर 11.3 से पुराना CUBRIDdb मिलने पर
> यह `SAWarning` चेतावनी देता है। यह driver श्रृंखला समर्थित है लेकिन अभी सत्यापित नहीं है, और
> अन्य CUBRID/Python संयोजन भी सत्यापित नहीं हैं; [ड्राइवर सत्यापन](SUPPORT_MATRIX.md#driver-verification)
> और [ज्ञात सीमाएँ](DRIVER_COMPAT.md#pypi-cubrid-python-93x-known-limitations) (अंग्रेज़ी) देखें।
> नई परियोजनाओं के लिए अनुशंसित pure-Python `[pycubrid]` driver (`cubrid+pycubrid://` URL) का
> उपयोग करें।

<img src="https://raw.githubusercontent.com/cubrid-lab/sqlalchemy-cubrid/main/docs/demo.gif" alt="sqlalchemy-cubrid डेमो" width="100%"/>

## त्वरित शुरुआत

ये छोटे उदाहरण मान लेते हैं कि `demodb` नामक एक डेटाबेस चल रहा है और `dba` खाते का पासवर्ड
`password` है; URL को अपने मानों से बदलें। इसके बजाय [पहला कनेक्शन गाइड](QUICKSTART.md)
(अंग्रेज़ी) बिना पासवर्ड वाले लोकल लैब डेटाबेस `testdb` का उपयोग करता है। ORM उदाहरण एक
`users` तालिका बनाता है; async insert उदाहरण अपनी एक अलग तालिका बनाता और हटाता है।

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

Async driver `cubrid+aiopycubrid://` है। नीचे दिए गए दोनों उदाहरण पूर्ण प्रोग्राम हैं:
प्रत्येक को दिए गए नाम से सेव करें और `python` से चलाएँ। उनका कोड `async def main()` के अंदर
चलता है, जिसे `asyncio.run(main())` शुरू करता है; सामान्य स्क्रिप्ट में किसी फ़ंक्शन के बाहर
`await` या `async with` लिखना `SyntaxError` है। प्रत्येक उदाहरण चलते हुए event loop के अंदर
अपना engine बनाता है और हमेशा `engine.dispose()` को await करता है।

इसे `async_first_query.py` के रूप में सेव करें और `python async_first_query.py` चलाएँ:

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

यह `2` प्रिंट करता है, जो डेटाबेस द्वारा गणना किया गया मान है।

#### PK प्राप्ति के साथ Async insert

CUBRID में `RETURNING` clause नहीं है। ORM inserts के लिए transaction ब्लॉक के अंदर
`await session.flush()` कॉल करें: यह INSERT भेजता है और commit से पहले ऑब्जेक्ट पर
auto-increment PK भर देता है।

इसे `async_insert_id.py` के रूप में सेव करें और `python async_insert_id.py` चलाएँ। यह अपनी
तालिका `sqlalchemy_async_example_notes` बनाता है, एक पंक्ति डालता है, एक नए सेशन से उसे
वापस पढ़ता है और तालिका को फिर हटा देता है; किसी स्टेटमेंट के विफल होने या Ctrl+C से रोकने पर
भी यह सफाई करता है। यदि उस नाम की तालिका पहले से मौजूद है, तो यह पहले स्टेटमेंट पर
`Class dba.sqlalchemy_async_example_notes already exists` के साथ रुकता है और उस तालिका
को नहीं छूता।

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

यह उत्पन्न हुई id (जो अलग-अलग डेटाबेस और रन में भिन्न हो सकती है) और नए सेशन द्वारा पढ़ी गई पंक्ति
को प्रिंट करता है:

```text
Inserted id=1
Read back: saved from asyncio
```

यदि तालिका बनाने और हटाने के बीच प्रक्रिया को अचानक समाप्त कर दिया जाए (उदाहरण के लिए `kill -9`
से), तो तालिका रह जाती है और अगला रन `already exists` पर रुकता है। इसकी टिप्पणी
`created by the sqlalchemy-cubrid async README example` इसकी पहचान करती है; जाँच के बाद
इसे `DROP TABLE sqlalchemy_async_example_notes` से हटा दें।

ऐसे raw Core inserts के लिए जहाँ आपको auto-increment PK चाहिए, स्टेटमेंट के बाद
`SELECT LAST_INSERT_ID()` चलाएँ ([ज्ञात सीमाएँ](#known-limitations) देखें)।

## विशेषताएँ

- SQLAlchemy standard types और CUBRID-विशिष्ट types के लिए type mapping — numeric, string, date/time, bit, LOB, collection, और JSON types
- SQL compilation -- SELECT, JOIN, CAST, LIMIT/OFFSET, subqueries, CTEs, window functions
- DML extensions -- `ON DUPLICATE KEY UPDATE`, `MERGE`, `REPLACE INTO`, `FOR UPDATE`, `TRUNCATE`
- DDL support -- `COMMENT`, `IF NOT EXISTS` / `IF EXISTS`, `AUTO_INCREMENT`
- Schema reflection -- tables, views, columns, PKs, FKs, indexes, unique constraints, comments
- `CubridImpl` के जरिए Alembic migrations (dialect load होते ही अपने-आप register)
- तीन CUBRID MVCC isolation levels — `READ COMMITTED` (डिफ़ॉल्ट), `REPEATABLE READ`, `SERIALIZABLE`
- Async support — pycubrid.aio के जरिए `create_async_engine("cubrid+aiopycubrid://...")`

<a id="known-limitations"></a>

## ज्ञात सीमाएँ

- **`RETURNING` नहीं** — `INSERT/UPDATE/DELETE ... RETURNING` समर्थित नहीं है; ORM के लिए ऑब्जेक्ट पर `id` भरने हेतु `await session.flush()` का उपयोग करें ([Async त्वरित शुरुआत](#async) देखें), या Core के लिए स्टेटमेंट के बाद `cursor.lastrowid` / `SELECT LAST_INSERT_ID()` का उपयोग करें ([generated primary keys](TROUBLESHOOTING.md#autoincrement-and-lastrowid), अंग्रेज़ी)
- **SQLAlchemy sequences समर्थित नहीं** — generated keys के लिए `AUTO_INCREMENT` उपयोग करें; CUBRID सर्वर `SERIAL` ऑब्जेक्ट और `SEQUENCE` collection अलग हैं ([उदाहरण](TROUBLESHOOTING.md#no-sequences--use-auto_increment), अंग्रेज़ी)
- **एक प्रभावी schema** — dialect कनेक्शन के डिफ़ॉल्ट schema को पहचानता है; `get_schema_names()` उसी एक schema को रिपोर्ट करता है और प्रत्येक reflection method `schema=` का सुसंगत रूप से सम्मान करता है (डिफ़ॉल्ट schema reflect होता है; कोई अन्य schema कोई तालिका या view नहीं लौटाता)। Owner-qualified cross-schema reflection समर्थित नहीं है।
- **Uncommitted DDL schema locks रखता है** — CUBRID में DDL transactional है (`ROLLBACK` उसे undo करता है; उसे पहले commit सिर्फ client autocommit करता है, जिसे dialect बंद रखता है), इसलिए डिफ़ॉल्ट रूप से पूरा Alembic upgrade एक transaction है (`transactional_ddl = True`) और commit होने तक छुई गई tables को lock रखता है; लंबे या बड़ी tables वाले migrations के लिए `transaction_per_migration=True` इस्तेमाल करें ([Alembic गाइड](ALEMBIC.md#transactional-ddl), अंग्रेज़ी)
- **केवल SQLAlchemy 2.0–2.1** — `<2.2` तक सीमित; SA 2.2 compatibility shims मौजूद हैं, लेकिन सलाहकार pre-release canary ने अभी तक किसी प्रकाशित 2.2 beta के इंस्टॉलेशन या अनुकूलता को प्रमाणित नहीं किया है ([#778](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/778), [विवरण](ARCHITECTURE.md))
- **Async के लिए pycubrid >= 1.8.0,<2.0 आवश्यक है** — `cubrid+aiopycubrid://` driver को वही async-capable pycubrid package line चाहिए जिसे यह परियोजना वर्तमान में सपोर्ट करती है
- **`CARDINALITY()` काम नहीं करता** — `func.cardinality()` वैकल्पिक मार्गदर्शन के साथ `CompileError` उठाता है; CUBRID सर्वर में यह एक [ज्ञात बग](https://github.com/cubrid-lab/.github/issues/3) है
- **आरक्षित शब्द स्वतः कोट होते हैं** — CUBRID के आरक्षित शब्दों (`day`, `count`, `value`, आदि) से मेल खाने वाले कॉलम नाम DDL में स्वतः double-quote किए जाते हैं; [आरक्षित शब्दों की सूची](https://github.com/cubrid-lab/.github/issues/5) देखें
- **Timezone type reflection** — CUBRID के `TIMESTAMPTZ`, `TIMESTAMPLTZ`, `DATETIMETZ` और `DATETIMELTZ` साधारण `TIMESTAMP`/`DATETIME` में सिमटने के बजाय अलग SQLAlchemy types (`sqlalchemy_cubrid.types.TIMESTAMPTZ`/`TIMESTAMPLTZ`/`DATETIMETZ`/`DATETIMELTZ`, प्रत्येक `timezone=True` के साथ) के रूप में reflect होते हैं ([#181](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/181), [#442](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/442)); [टाइप मैपिंग](TYPES.md#type-reflection-ischema_names-only) (अंग्रेज़ी) देखें

## दस्तावेज़ीकरण

| गाइड | विवरण |
|---|---|
| [आपका पहला कनेक्शन](QUICKSTART.md) | यहाँ से शुरू करें: डेटाबेस तैयार करें, पहली क्वेरी, पहली सेव की गई पंक्ति, पहले कनेक्शन की समस्याएँ |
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

अनुशंसित तरीका pure-Python `pycubrid` driver है: `create_engine("cubrid+pycubrid://dba:password@localhost:33000/demodb")`। इस driver को CUBRID native libraries की आवश्यकता नहीं है। `[pycubrid]` extra SQLAlchemy के async bridge के लिए `greenlet` भी इंस्टॉल करता है; संगत wheel उपलब्ध न होने पर build tools आवश्यक हो सकते हैं। मूल `cubrid://` URL CUBRIDdb C-extension driver का उपयोग करता है, जिसके दो समर्थित इंस्टॉलेशन विकल्प हैं: `[cubriddb]` (या `[cubrid]`) extra PyPI का `CUBRID-Python` 9.3.0 रिलीज़ इंस्टॉल करता है, जिसकी [ज्ञात सीमाएँ](DRIVER_COMPAT.md#pypi-cubrid-python-93x-known-limitations) हैं, या आप इसे cubrid-python v11.3.0.51 स्रोत रिलीज़ से बना सकते हैं, जिसका CI में परीक्षण होता है। इसे स्पष्ट रूप से चुनने के लिए `cubrid+cubriddb://` का उपयोग करें।

### क्या sqlalchemy-cubrid SQLAlchemy 2.0–2.1 को सपोर्ट करता है?

हाँ। sqlalchemy-cubrid, SQLAlchemy 2.0–2.1 के लिए बनाया गया है और `Session.execute()`, typed `Mapped[]` columns, और statement caching सहित 2.0-style API को सपोर्ट करता है।

### क्या sqlalchemy-cubrid Alembic migrations को सपोर्ट करता है?

हाँ। `pip install "sqlalchemy-cubrid[alembic]"` के साथ इंस्टॉल करें। CUBRID migration implementation dialect load होते ही खुद register हो जाता है, इसलिए synchronous URLs के साथ default `env.py` बिना बदलाव के काम करता है; `cubrid+aiopycubrid://` के लिए Alembic का async template (`alembic init -t async`) इस्तेमाल करें। CUBRID में DDL transactional है, इसलिए डिफ़ॉल्ट रूप से fail हुआ `alembic upgrade` version bump समेत पूरा rollback होता है; लंबे या बड़ी tables वाले migrations में हर revision के बाद commit करने के लिए `transaction_per_migration=True` सेट करें।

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

`cubrid://` C-extension driver (CUBRIDdb) का उपयोग करता है जिसे compilation की आवश्यकता होती है। `cubrid+pycubrid://` pure Python driver का उपयोग करता है जिसे CUBRID native libraries की आवश्यकता नहीं है। `[pycubrid]` extra में `greenlet` शामिल है; संगत wheel उपलब्ध न होने पर build tools आवश्यक हो सकते हैं। `cubrid+aiopycubrid://` pure Python driver के async variant का उपयोग करता है, जो `create_async_engine` और `AsyncSession` के साथ काम करता है।

> **अनुशंसा:** नई परियोजनाओं के लिए `cubrid+pycubrid://` (pure Python driver, बिना CUBRID native libraries के) को प्राथमिकता दें। `[pycubrid]` extra की `greenlet` dependency के लिए build tools की आवश्यकता हो सकती है। जब आपको विशेष रूप से C-extension driver की आवश्यकता हो, तो `cubrid+cubriddb://` का उपयोग करें, जिसे `[cubriddb]` extra से इंस्टॉल किया जाता है या cubrid-python v11.3.0.51 स्रोत रिलीज़ से बनाया जाता है।

### क्या sqlalchemy-cubrid async को सपोर्ट करता है?

हाँ। pycubrid async driver के साथ `create_async_engine("cubrid+aiopycubrid://...")` का उपयोग करें। `pycubrid>=1.8.0,<2.0` आवश्यक है। दोनों pycubrid dialects `pool_pre_ping` के लिए native `Connection.ping(False)` / `AsyncConnection.ping(False)` का उपयोग करते हैं, और सभी Core व ORM features `AsyncSession` के साथ काम करते हैं।


## संबंधित परियोजनाएँ

- [pycubrid](https://github.com/cubrid-lab/pycubrid) — CUBRID के लिए शुद्ध Python DB-API 2.0 ड्राइवर
- [cubrid-cookbook-python](https://github.com/cubrid-lab/cubrid-cookbook-python) — CUBRID के लिए production-ready Python उदाहरण

## रोडमैप

इस परियोजना की दिशा और अगले milestones के लिए [`ROADMAP.md`](https://github.com/cubrid-lab/sqlalchemy-cubrid/blob/main/ROADMAP.md) देखें।


## योगदान

दिशानिर्देशों के लिए [CONTRIBUTING.md](https://github.com/cubrid-lab/sqlalchemy-cubrid/blob/main/CONTRIBUTING.md) और development setup के लिए [docs/DEVELOPMENT.md](DEVELOPMENT.md) देखें।

### पहला योगदान

CUBRID में नए हैं? वह रिपॉजिटरी चुनें जो उस कार्य से मेल खाती हो जिस पर आप काम करना चाहते हैं:

- दस्तावेज़ीकरण और चलने योग्य उदाहरण: [cubrid-cookbook-python](https://github.com/cubrid-lab/cubrid-cookbook-python)
- Pure-Python driver सुधार: [pycubrid](https://github.com/cubrid-lab/pycubrid)
- SQLAlchemy dialect सुधार: [sqlalchemy-cubrid](https://github.com/cubrid-lab/sqlalchemy-cubrid)
- CUBRID MCP सर्वर योगदान: [cubrid-mcp-server](https://github.com/cubrid-lab/cubrid-mcp-server) — CUBRID schemas देखने और read-only क्वेरी चलाने के लिए MCP सर्वर; इसके खुले [good first issues](https://github.com/cubrid-lab/cubrid-mcp-server/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22+no%3Aassignee) से शुरू करें।

अधिकांश पहले issues को CONTRIBUTING.md में दिए गए ऑफ़लाइन परीक्षणों से विकसित और जाँचा जा सकता है — Docker या CUBRID सर्वर की आवश्यकता नहीं है। लाइव CUBRID सत्यापन CI और मेंटेनर पूरा कर सकते हैं।

खुले [`good first issue`](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22+no%3Aassignee) कार्य देखें।

## सहायता प्राप्त करें

पहले [पहला कनेक्शन गाइड](https://cubrid-lab.github.io/sqlalchemy-cubrid/QUICKSTART/) और
[समस्या निवारण गाइड](https://cubrid-lab.github.io/sqlalchemy-cubrid/TROUBLESHOOTING/) पढ़ें।
उपयोग संबंधी प्रश्नों के लिए
[GitHub Discussions](https://github.com/cubrid-lab/sqlalchemy-cubrid/discussions) का उपयोग करें।
पुनरुत्पादनीय बग्स के लिए
[बग रिपोर्ट टेम्पलेट](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/new?template=bug_report.yml)
का उपयोग करें। रिपोर्टिंग के सभी विकल्पों के लिए
[SUPPORT.md](https://github.com/cubrid-lab/sqlalchemy-cubrid/blob/main/SUPPORT.md) देखें।
सुरक्षा कमज़ोरियों की रिपोर्ट सार्वजनिक issues में नहीं, बल्कि निजी रूप से करें (अगला अनुभाग देखें)।

## सुरक्षा

कमज़ोरियों की रिपोर्ट GitHub की निजी vulnerability reporting के माध्यम से करें (वैकल्पिक रूप से ईमेल) -- विवरण के लिए [SECURITY.md](https://github.com/cubrid-lab/sqlalchemy-cubrid/blob/main/SECURITY.md) देखें। सुरक्षा चिंताओं के लिए सार्वजनिक issues न खोलें।

## अस्वीकरण

> यह परियोजना [CUBRID Lab](https://github.com/cubrid-lab) का हिस्सा है, जो CUBRID डेवलपर टूलिंग के लिए एक स्वतंत्र ओपन-सोर्स पहल है, और यह CUBRID Corporation या आधिकारिक CUBRID परियोजना से संबद्ध, प्रायोजित या समर्थित नहीं है।


## लाइसेंस

MIT -- [LICENSE](https://github.com/cubrid-lab/sqlalchemy-cubrid/blob/main/LICENSE) देखें।
