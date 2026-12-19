# TypeWords Account & Cloud Data API

Pure Python standard library service (`http.server` + `sqlite3`). No third-party dependencies.

## Run

```bash
python3 server/typewords_api.py --host 127.0.0.1 --port 8795 --data-dir /home/ubuntu/services/typewords/data
```

Data layout:

```text
<data-dir>/
├── typewords.db        # SQLite (WAL): users / sessions / user_data / user_files
└── files/<user_id>/    # custom article audio files
```

## Frontend integration

- `app/core/utils/cloud.ts` — auth token + REST client + audio file sync
- `app/core/composables/useDataSyncPersistence.ts` — per-type last-write-wins sync
- `app/core/composables/useAccount.ts` — login / register / logout / change password
- `app/pages/login.vue` — login & register page (`/login`)
- Settings → Account & Sync — account state, sync now, change password

Legacy ZIP / JSON exports are imported from Settings → Data Management (`importData`), persisted locally, and force-pushed to the current account (including `mp3/` files) when logged in.

## API summary

| Method | Path | Auth | Description |
| --- | --- | --- | --- |
| GET | `/api/health` | no | Health check |
| POST | `/api/auth/register` | no | `{username, password}` → token |
| POST | `/api/auth/login` | no | `{username, password}` → token |
| POST | `/api/auth/logout` | Bearer | Revoke session |
| GET | `/api/auth/me` | Bearer | Current user |
| POST | `/api/auth/password` | Bearer | `{old_password, new_password}` → new token |
| GET | `/api/data/meta?types=a,b` | Bearer | `{rows:[{type, updated_at, data_version}]}` |
| GET | `/api/data/rows?types=a,b` | Bearer | `{rows:[{type, data, data_version, updated_at}]}` |
| POST | `/api/data` | Bearer | `{rows:[...]}` upsert |
| GET/PUT | `/api/data/<type>` | Bearer | Single data type |
| GET | `/api/files` | Bearer | `{files:[{id, size, mime, updated_at}]}` |
| PUT/GET/DELETE | `/api/files/<id>` | Bearer | Upload / download / delete audio file |
| DELETE | `/api/files` | Bearer | Delete all audio files of current user |

Data types: `dict`, `setting`, `practice_word`, `practice_article`.
