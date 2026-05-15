# Backend Database

Dokumen ini menjelaskan layer database backend yang saat ini sudah disiapkan.

## Tujuan

Layer database berfungsi sebagai fondasi ORM, session management, dan migration untuk domain backend. Dibanding service dan repository, area ini sudah lebih matang.

## Stack Database

Backend menggunakan:

- PostgreSQL sebagai database utama
- `asyncpg` sebagai driver async
- SQLAlchemy 2.0 async ORM
- Alembic untuk migration

Konfigurasi koneksi dibaca dari `DATABASE_URL` di `.env` melalui [`backend/app/core/config.py`](../app/core/config.py).

## Struktur Layer `db/`

File utama di [`backend/app/db/`](../app/db/) adalah:

- [`base.py`](../app/db/base.py)
  Mendefinisikan `Base` sebagai `DeclarativeBase`.
- [`mixins.py`](../app/db/mixins.py)
  Menyediakan mixin `UUIDPrimaryKeyMixin`, `TimestampMixin`, dan `CreatedAtMixin`.
- [`session.py`](../app/db/session.py)
  Membuat async engine, `async_sessionmaker`, dan dependency `get_session()`.
- [`import_models.py`](../app/db/import_models.py)
  Memastikan seluruh model di-import agar terdaftar di `Base.metadata`.

## Session dan Engine

Engine database dibuat satu kali di `session.py` dengan karakteristik:

- memakai `settings.database_url`
- `echo=settings.debug`
- `pool_pre_ping=True`

Session factory memakai:

- `expire_on_commit=False`
- `autoflush=False`

Dependency `get_session()` sudah siap untuk dipakai pada route atau repository yang akan menggunakan `AsyncSession`.

## Model ORM yang Sudah Ada

Model yang saat ini sudah terdaftar mencakup:

- `User`
- `Teacher`
- `Student`
- `SchoolClass`
- `Subject`
- `ClassSubject`
- `TeachingAssignment`
- `AcademicYear`
- `LearningModule`
- `ModuleChunk`
- `ChatSession`
- `ChatMessage`
- `ChatLimit`
- `ClassMigration`
- `AuditLog`
- `ExportLog`

Model-model ini tersebar di [`backend/app/models/`](../app/models/).

## Karakteristik Skema Saat Ini

Secara umum skema ORM sudah memiliki:

- UUID primary key
- timestamp pada banyak tabel
- relasi foreign key untuk domain inti
- unique constraint pada beberapa tabel relasional penting
- enum untuk role user, status modul, sender chat, dan export type

Contoh relasi yang sudah disiapkan:

- `users` ke `teachers` dan `students`
- `classes` ke `academic_years`, `teachers`, `students`, `modules`
- `teaching_assignments` ke `teachers`, `classes`, `subjects`, `academic_years`
- `chat_sessions` ke `students`, `classes`, `subjects`, `academic_years`
- `modules` ke `module_chunks`

## Alembic

Project sudah memiliki setup Alembic:

- [`backend/alembic/env.py`](../alembic/env.py)
- [`backend/alembic.ini`](../alembic.ini)

Alembic membaca `Base.metadata` dari model ORM yang di-import melalui `app.db.import_models`.

Catatan penting:

- folder `backend/alembic/versions/` masih kosong
- initial migration belum dibuat
- artinya skema ORM sudah ada, tetapi skema database fisik belum dikunci lewat migration versioned

## Hubungan dengan Layer Lain

Layer database menjadi fondasi untuk:

- `repositories/` yang nantinya melakukan query dan persistence
- `services/` yang membutuhkan transaksi
- `api/` melalui dependency session

Saat ini repository belum memakai session secara nyata, tetapi fondasinya sudah siap.

## Referensi Review Skema

Untuk evaluasi lebih detail terhadap kesesuaian model ORM dengan SRS, baca [Database Model Review](./database-model-review.md).

Dokumen review itu membahas:

- gap integritas domain
- kebutuhan migration awal
- kecukupan index dan constraint
- mismatch model terhadap kebutuhan API dan use case
