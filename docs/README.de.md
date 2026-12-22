<!-- CUBRID-LAB-ICON:START -->
<p align="center">
  <a href="https://github.com/cubrid-lab/brand"><img src="https://raw.githubusercontent.com/cubrid-lab/brand/e55990a6a0b2c3b0d133985951d41e42b62a8588/dist/icons/sqlalchemy-cubrid.svg" alt="sqlalchemy-cubrid icon (CUBRID Lab brand repository)" width="120"></a>
</p>
<!-- CUBRID-LAB-ICON:END -->

# sqlalchemy-cubrid

> 🌐 Community translation of [README.md](https://github.com/cubrid-lab/sqlalchemy-cubrid/blob/main/README.md) — English is canonical; this translation may lag behind the original. The `translation-sync` CI check flags drift, and maintainers open resync PRs.

**SQLAlchemy-2.0–2.1-Dialekt für die CUBRID-Datenbank** — Python-ORM, Schema-Reflexion, Alembic-Migrationen und Typzuordnung für SQLAlchemy und CUBRID-spezifische Typen.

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

> **Status: Production/Stable** — Stabiler, gewarteter SQLAlchemy-Dialekt für CUBRID 10.2–11.4. Normale PRs durchlaufen Offline-CI; für risikoreiche Änderungen kommen Live-Datenbank-Integrationstests hinzu.

## Hier beginnen

CUBRID ist ein **separat laufender Datenbankserver**. Die Installation von
`sqlalchemy-cubrid` oder `pycubrid` installiert weder CUBRID noch legt sie eine
Datenbank an. Wenn Sie neu anfangen, folgen Sie
[Erste Verbindung zu CUBRID mit SQLAlchemy](QUICKSTART.md) (englisch):
Wählen Sie einen vorhandenen Server oder richten Sie das lokale Docker-Testlabor
ein, und führen Sie mit dem empfohlenen
`sqlalchemy-cubrid[pycubrid]`-Treiber die erste Abfrage und das erste INSERT aus.
Die übrigen Abschnitte dienen danach als Nachschlagewerk.

## Warum sqlalchemy-cubrid?

CUBRID ist eine leistungsstarke relationale Open-Source-Datenbank, die in
koreanischen Behörden und Unternehmensanwendungen weit verbreitet ist. Bislang
gab es keinen aktiv gepflegten SQLAlchemy-Dialekt, der die moderne 2.0–2.1-API
unterstützt.

**sqlalchemy-cubrid** schließt diese Lücke:

- Vollständiger SQLAlchemy-2.0–2.1-Dialekt mit **Statement-Caching** und **PEP-561-Typisierung**
- **Umfangreiche Offline-Testsuite** — zum Ausführen ist keine Datenbank erforderlich; CI erzwingt im `offline-tests`-Job eine Mindestabdeckung von 95 % (`--cov-fail-under=95`)
- **Nebenläufigkeits-Stresstests** — `QueuePool`-basierte synchrone Threads + `asyncio.gather`-Workloads gegen echtes CUBRID validiert
- **SQLAlchemy-2.1-fähiger Compat-Shim** — Zugriff auf private APIs in `_compat.py` gekapselt (bis zur vollständigen SA-2.1-Validierung weiterhin auf `<2.2` festgelegt)
- Gegen **4 CUBRID-Versionen** (10.2, 11.0, 11.2, 11.4) auf **Python 3.11 -- 3.15** getestet
- CUBRID-spezifische DML-Konstrukte: `ON DUPLICATE KEY UPDATE`, `MERGE`, `REPLACE INTO`
- Alembic-Migrationsunterstützung sofort einsatzbereit
- **Drei Treiberoptionen** — C-Erweiterung (`cubrid://`), reines Python (`cubrid+pycubrid://`) oder asynchrones reines Python (`cubrid+aiopycubrid://`)

## Architektur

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

Siehe [vollständige Kommunikationsarchitektur](ARCHITECTURE.md#end-to-end-communication-architecture) für den Weg über Broker, CAS und CCI (auf Englisch).

```mermaid
flowchart TD
    expr["SQL Expression"] --> compiler["CubridSQLCompiler"] --> sql["SQL String"]
```

## Anforderungen

- Python 3.11 oder neuer
- SQLAlchemy 2.0.53 – 2.1
- **Empfohlen:** [pycubrid](https://github.com/cubrid-lab/pycubrid) (reines Python, synchron/async; `cubrid+pycubrid://`)
- **Alternative:** die CUBRIDdb-C-Erweiterung (`cubrid://`) mit einer von zwei unterstützten Installationsarten: `pip install "sqlalchemy-cubrid[cubriddb]"` (oder `[cubrid]`) installiert die PyPI-Version `CUBRID-Python` 9.3.0, oder Sie bauen sie aus dem Quellrelease [cubrid-python v11.3.0.51](https://github.com/CUBRID/cubrid-python), das in der CI getestet wird. Die PyPI-Version 9.3.0 läuft nicht in der CI und hat bekannte Einschränkungen ([Treiberhinweise](DRIVER_COMPAT.md)).

## Installation

```bash
pip install sqlalchemy-cubrid
```

Mit dem Pure-Python-Treiber (synchron und asynchron):

```bash
pip install "sqlalchemy-cubrid[pycubrid]"
```

Das Extra `[pycubrid]` unterstützt `cubrid+pycubrid://` und `cubrid+aiopycubrid://`
und enthält SQLAlchemys `asyncio`-Extra (`greenlet`). Wenn kein kompatibles Wheel
verfügbar ist, benötigt die Installation von `greenlet` möglicherweise Build-Werkzeuge.

Mit Alembic-Unterstützung:

```bash
pip install "sqlalchemy-cubrid[alembic]"
```

## Schnellstart

### Core (Verbindungsebene)

```python
from sqlalchemy import create_engine, text

engine = create_engine("cubrid+pycubrid://dba:password@localhost:33000/demodb")

with engine.connect() as conn:
    result = conn.execute(text("SELECT 1"))
    print(result.scalar())
```

### ORM (Sitzungsebene)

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

## Funktionen

- Typzuordnung für SQLAlchemy-Standardtypen und CUBRID-spezifische Typen — numerische, String-, Datum/Zeit-, Bit-, LOB-, Collection- und JSON-Typen
- SQL-Kompilierung -- SELECT, JOIN, CAST, LIMIT/OFFSET, Unterabfragen, CTEs, Fensterfunktionen
- DML-Erweiterungen -- `ON DUPLICATE KEY UPDATE`, `MERGE`, `REPLACE INTO`, `FOR UPDATE`, `TRUNCATE`
- DDL-Unterstützung -- `COMMENT`, `IF NOT EXISTS` / `IF EXISTS`, `AUTO_INCREMENT`
- Schema-Reflexion -- Tabellen, Views, Spalten, PKs, FKs, Indizes, Unique-Constraints, Kommentare
- Alembic-Migrationen über `CubridImpl` (wird beim Laden des Dialekts automatisch registriert)
- Drei CUBRID-MVCC-Isolationsstufen — `READ COMMITTED` (Standard), `REPEATABLE READ`, `SERIALIZABLE`
- Async-Unterstützung — `create_async_engine("cubrid+aiopycubrid://...")` über pycubrid.aio

## Bekannte Einschränkungen

- **Kein `RETURNING`** — `INSERT/UPDATE/DELETE ... RETURNING` wird nicht unterstützt; stattdessen `cursor.lastrowid` oder `LAST_INSERT_ID()` verwenden
- **SQLAlchemy-Sequenzen nicht unterstützt** — für generierte Schlüssel `AUTO_INCREMENT` verwenden; Server-`SERIAL` und die `SEQUENCE`-Sammlung sind verschieden
- **Ein effektives Schema** — der Dialekt reflektiert nur das Standardschema der Verbindung, nicht eigentümerübergreifend
- **Nicht committetes DDL hält Schemasperren** — DDL ist in CUBRID transaktional (`ROLLBACK` macht es rückgängig; vorzeitig committet es nur das Client-Autocommit, das der Dialekt abschaltet), daher ist ein Alembic-Upgrade standardmäßig eine einzige Transaktion (`transactional_ddl = True`) und hält die betroffenen Tabellen bis zum Commit gesperrt; für lange Migrationen oder große Tabellen `transaction_per_migration=True` verwenden
- **Nur SQLAlchemy 2.0–2.1** — wegen interner API-Abhängigkeiten auf `<2.2` festgelegt ([Details](ARCHITECTURE.md))
- **Async erfordert pycubrid >= 1.8.0,<2.0** — der Treiber `cubrid+aiopycubrid://` benötigt die von diesem Projekt aktuell unterstützte async-fähige pycubrid-Paketlinie

## Dokumentation

| Leitfaden | Beschreibung |
|---|---|
| [Verbindung](CONNECTION.md) | Verbindungszeichenfolgen, URL-Format, Treibereinrichtung, Pool-Tuning |
| [Typzuordnung](TYPES.md) | Vollständige Typzuordnung, CUBRID-spezifische Typen, Sammlungstypen |
| [DML-Erweiterungen](DML_EXTENSIONS.md) | ON DUPLICATE KEY UPDATE, MERGE, REPLACE INTO, Query-Trace |
| [Isolationsstufen](ISOLATION_LEVELS.md) | Die drei CUBRID-MVCC-Isolationsstufen, Konfiguration |
| [Alembic-Migrationen](ALEMBIC.md) | Einrichtung, Konfiguration, Einschränkungen, Batch-Workarounds |
| [Feature-Unterstützung](FEATURE_SUPPORT.md) | Vergleich mit MySQL, PostgreSQL, SQLite |
| [ORM-Kochbuch](ORM_COOKBOOK.md) | Praktische ORM-Beispiele, Beziehungen, Abfragen |
| [Entwicklung](DEVELOPMENT.md) | Entwicklungsumgebung, Tests, Docker, Abdeckung, CI/CD |
| [Treiberkompatibilität](DRIVER_COMPAT.md) | CUBRID-Python-Treiberversionen und bekannte Probleme |
| [Fehlerbehebung](TROUBLESHOOTING.md) | Häufige Probleme, Fehlerlösungen, Debugging-Techniken |
| [Asynchrone Verbindung](CONNECTION.md#async-connection) | Einrichtung einer Async-Engine mit `cubrid+aiopycubrid://` |

## Kompatibilitätsmatrix

| Komponente | Unterstützte Versionen |
|---|---|
| Python | 3.11, 3.12, 3.13, 3.14, 3.15 |
| CUBRID | 10.2, 11.0, 11.2, 11.4 |
| SQLAlchemy | 2.0–2.1 |
| Alembic | >=1.7.2 |
| pycubrid (sync) | >=1.8.0,<2.0 |
| pycubrid (async) | >=1.8.0,<2.0 |

## FAQ

### Wie verbinde ich mich mit SQLAlchemy zu CUBRID?

```python
from sqlalchemy import create_engine
engine = create_engine("cubrid+pycubrid://dba:password@localhost:33000/demodb")
```

Für den Pure-Python-Treiber (keine nativen CUBRID-Bibliotheken erforderlich): `create_engine("cubrid+pycubrid://dba@localhost:33000/demodb")`. Die `greenlet`-Abhängigkeit des `[pycubrid]`-Extras benötigt möglicherweise Build-Werkzeuge, wenn kein kompatibles Wheel verfügbar ist.

### Unterstützt sqlalchemy-cubrid SQLAlchemy 2.0–2.1?

Ja. sqlalchemy-cubrid wurde für SQLAlchemy 2.0–2.1 entwickelt und unterstützt die API im 2.0-Stil einschließlich `Session.execute()`, typisierter `Mapped[]`-Spalten und Statement-Caching.

### Unterstützt sqlalchemy-cubrid Alembic-Migrationen?

Ja. Installieren Sie mit `pip install "sqlalchemy-cubrid[alembic]"`. Die CUBRID-Migrationsimplementierung registriert sich beim Laden des Dialekts selbst, daher funktioniert die Standard-`env.py` mit synchronen URLs unverändert; für `cubrid+aiopycubrid://` verwenden Sie Alembics async-Vorlage (`alembic init -t async`). DDL ist in CUBRID transaktional, daher wird ein fehlgeschlagenes `alembic upgrade` standardmäßig vollständig zurückgerollt, einschließlich der Versionsänderung; für lange Migrationen oder große Tabellen setzen Sie `transaction_per_migration=True`, um nach jeder Revision zu committen.

### Welche Python-Versionen werden unterstützt?

Python 3.11, 3.12, 3.13, 3.14 und 3.15 (Standard-GIL-Builds).

### Unterstützt CUBRID RETURNING-Klauseln?

Nein. CUBRID unterstützt weder `INSERT ... RETURNING` noch `UPDATE ... RETURNING`. Verwenden Sie stattdessen `cursor.lastrowid` oder `SELECT LAST_INSERT_ID()`.

### Wie verwende ich ON DUPLICATE KEY UPDATE mit CUBRID?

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

### Was ist der Unterschied zwischen `cubrid://` und `cubrid+pycubrid://`?

`cubrid://` verwendet den C-Erweiterungstreiber (CUBRIDdb), der eine Kompilierung erfordert. `cubrid+pycubrid://` verwendet den Pure-Python-Treiber ohne native CUBRID-Bibliotheken. Das `[pycubrid]`-Extra enthält `greenlet`; ohne kompatibles Wheel werden möglicherweise Build-Werkzeuge benötigt. `cubrid+aiopycubrid://` verwendet die asynchrone Variante des Pure-Python-Treibers für die Verwendung mit `create_async_engine` und `AsyncSession`.

### Unterstützt sqlalchemy-cubrid Async?

Ja. Verwenden Sie `create_async_engine("cubrid+aiopycubrid://...")` mit dem pycubrid-Async-Treiber. Erfordert `pycubrid>=1.8.0,<2.0`. Beide pycubrid-Dialekte verwenden für `pool_pre_ping` das native `Connection.ping(False)` / `AsyncConnection.ping(False)`, und alle Core- und ORM-Funktionen arbeiten mit `AsyncSession`.


## Verwandte Projekte

- [pycubrid](https://github.com/cubrid-lab/pycubrid) — Reiner Python-DB-API-2.0-Treiber für CUBRID
- [cubrid-cookbook-python](https://github.com/cubrid-lab/cubrid-cookbook-python) — Produktionsreife Python-Beispiele für CUBRID

## Roadmap

Siehe [`ROADMAP.md`](https://github.com/cubrid-lab/sqlalchemy-cubrid/blob/main/ROADMAP.md) für die Ausrichtung des Projekts und die nächsten Meilensteine.


## Mitwirken

Siehe [CONTRIBUTING.md](https://github.com/cubrid-lab/sqlalchemy-cubrid/blob/main/CONTRIBUTING.md) für Hinweise und [docs/DEVELOPMENT.md](DEVELOPMENT.md) für die Entwicklungsumgebung.

## Sicherheit

Melden Sie Schwachstellen vertraulich über GitHubs Private Vulnerability Reporting (alternativ per E-Mail) -- siehe [SECURITY.md](https://github.com/cubrid-lab/sqlalchemy-cubrid/blob/main/SECURITY.md). Erstellen Sie keine öffentlichen Issues für Sicherheitsprobleme.

## Lizenz

MIT -- siehe [LICENSE](https://github.com/cubrid-lab/sqlalchemy-cubrid/blob/main/LICENSE).
