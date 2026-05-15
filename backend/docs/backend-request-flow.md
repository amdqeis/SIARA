# Backend Request Flow

Dokumen ini menjelaskan bagaimana request bergerak di backend berdasarkan struktur kode yang ada saat ini.

## Tujuan

Tujuan flow ini adalah membantu engineer baru memahami titik masuk utama backend dan mengetahui bagian mana yang sudah aktif, mana yang baru berupa boundary, dan mana yang masih placeholder.

## Alur Tingkat Tinggi

Request masuk ke aplikasi dalam urutan berikut:

1. `main.py` mengekspor `app` dari [`backend/app/main.py`](../app/main.py).
2. `create_app()` membuat instance `FastAPI` dan memasang middleware, health endpoint, exception handler, dan router API v1.
3. `api_router` di [`backend/app/api/v1/router.py`](../app/api/v1/router.py) memilih route domain yang sesuai.
4. Route domain di `backend/app/api/routes/*.py` menerima request dan memvalidasi payload menggunakan schema Pydantic dari `backend/app/schemas/`.
5. Pada desain target, route akan meneruskan request ke service di `backend/app/services/`.
6. Service akan memanggil repository di `backend/app/repositories/`.
7. Repository akan berinteraksi dengan model ORM di `backend/app/models/` menggunakan session async dari `backend/app/db/session.py`.
8. Jika diperlukan, service juga akan berinteraksi dengan integration boundary di `backend/app/integrations/`.

## Kondisi Aktual Saat Ini

Flow di atas belum sepenuhnya aktif.

- `main.py` dan `api_router` sudah aktif.
- Payload validation melalui schema sudah siap pada banyak domain.
- Mayoritas route domain saat ini langsung memanggil helper `not_implemented()` dari [`backend/app/common/placeholders.py`](../app/common/placeholders.py).
- Akibatnya, request domain umumnya berhenti di layer route dan menghasilkan `501 Not Implemented`.

## Health Flow

Flow yang sudah benar-benar berjalan saat ini adalah health check:

1. Request masuk ke `/health` atau `/api/v1/health`.
2. Handler memanggil `build_health_response()` dari [`backend/app/common/health.py`](../app/common/health.py).
3. Response dikembalikan dengan model `HealthResponse` dari [`backend/app/common/responses.py`](../app/common/responses.py).

Flow ini berguna sebagai contoh bentuk minimal request yang sudah selesai.

## Error dan Placeholder Flow

Saat route domain masih placeholder, alurnya adalah:

1. Route menerima request.
2. Route memanggil `not_implemented(feature_code)`.
3. Helper melempar `FeatureNotImplementedError`.
4. Exception handler di [`backend/app/core/exceptions.py`](../app/core/exceptions.py) mengubahnya menjadi response JSON `501`.

Pendekatan ini membuat kontrak endpoint bisa didaftarkan lebih awal sambil menunda business logic.

## Flow yang Ditargetkan

Saat service dan repository mulai diimplementasikan, flow idealnya menjadi:

1. Route fokus pada HTTP concerns:
   parsing request, schema validation, dependency injection, status code
2. Service fokus pada use case:
   validasi aturan bisnis, transaksi, orkestrasi domain, integrasi eksternal
3. Repository fokus pada query database:
   membaca dan menulis model ORM dengan `AsyncSession`
4. Integration client fokus pada boundary provider:
   AI answer generation, vector indexing/search, file storage

## Titik Penting untuk Implementasi

- `require_roles()` dan `get_current_user()` di [`backend/app/core/rbac.py`](../app/core/rbac.py) sudah menjadi titik masuk otorisasi, tetapi resolusi token dan user belum aktif.
- `get_session()` di [`backend/app/db/session.py`](../app/db/session.py) sudah siap dipakai sebagai dependency database.
- Schema Pydantic domain sudah cukup untuk mengunci bentuk request dasar, tetapi banyak response schema masih tipis untuk use case list/detail nyata.
