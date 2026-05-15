# Backend Integrations

Dokumen ini menjelaskan boundary integrasi eksternal yang sudah disiapkan pada backend.

## Tujuan

Backend sudah memisahkan concern integrasi ke folder `backend/app/integrations/` agar business logic tidak langsung terikat pada implementasi vendor tertentu.

Pendekatan ini berguna untuk:

- memisahkan interface dari implementasi provider
- memudahkan testing
- menjaga service tetap fokus pada use case

## Struktur Integrasi

Backend saat ini memiliki tiga boundary utama:

- AI provider
- vector search provider
- storage provider

Semua boundary ini masih berada pada tahap interface/protocol dan stub.

## AI Integration

File utama: [`backend/app/integrations/ai/client.py`](../app/integrations/ai/client.py)

Komponen yang tersedia:

- `AIClient` sebagai `Protocol`
- `StubAIClient` sebagai placeholder implementasi

Kontrak yang diharapkan:

- menerima `question`
- menerima daftar `context`
- mengembalikan jawaban teks

Status saat ini:

- boundary sudah jelas
- provider nyata belum dipilih dan belum diimplementasikan

## Vector Integration

File utama: [`backend/app/integrations/vector/client.py`](../app/integrations/vector/client.py)

Komponen yang tersedia:

- `VectorSearchClient` sebagai `Protocol`
- `StubVectorSearchClient` sebagai placeholder

Kontrak yang diharapkan:

- `index_chunk()` untuk mengindeks potongan modul
- `search()` untuk mengambil chunk relevan berdasarkan query, class, dan subject

Status saat ini:

- contract untuk indexing dan retrieval sudah ada
- backend belum terhubung ke provider vector nyata

## Storage Integration

File utama: [`backend/app/integrations/storage/client.py`](../app/integrations/storage/client.py)

Komponen yang tersedia:

- `StorageClient` sebagai `Protocol`
- `LocalStorageClient` sebagai placeholder

Kontrak yang diharapkan:

- `save()` untuk menyimpan file dan mengembalikan URL
- `delete()` untuk menghapus file yang sudah disimpan

Status saat ini:

- contract file storage sudah ada
- implementasi local storage nyata belum aktif

## Hubungan dengan Konfigurasi

Settings terkait integrasi ada di [`backend/app/core/config.py`](../app/core/config.py) dan `.env.example`.

Variabel yang relevan:

- `AI_PROVIDER`
- `VECTOR_PROVIDER`
- `UPLOAD_DIR`
- `MAX_UPLOAD_MB`

Saat ini nilai konfigurasi lebih berfungsi sebagai sinyal intent arsitektur daripada pemilih implementasi yang sudah berjalan penuh.

## Hubungan dengan Domain

Boundary integrasi ini nantinya dipakai terutama oleh:

- `services/chat.py` untuk AI answer generation
- `services/module_processing.py` untuk chunking, embedding, dan indexing
- `services/files.py` dan `services/modules.py` untuk penyimpanan file modul
- `services/exports.py` jika export file perlu disimpan

Karena service-service tersebut masih placeholder, layer integrasi saat ini belum dipakai dalam flow request nyata.
