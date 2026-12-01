# API spec (v0)

Base path: `/api`. All responses are JSON. Timestamps are ISO 8601 in UTC.

## Errors
Every error response has this shape:
```json
{"error": {"code": "DEVICE_NOT_FOUND", "message": "Device 99 does not exist"}}
```

| HTTP | code | When |
|---|---|---|
| 404 | `DEVICE_NOT_FOUND` | the `{id}` in the path is not a device |
| 404 | `NOT_FOUND` | unknown route |
| 422 | `VALIDATION_ERROR` | a query or path parameter is invalid |
| 500 | `INTERNAL_ERROR` | unexpected server error |

## Types

### Device
| field | type | notes |
|---|---|---|
| id | integer | |
| name | string | e.g. `A-CNC-01` |
| line | string | production line, e.g. `Line A` |
| type | string | `CNC`, `Robot`, `Conveyor`, `Press` |
| status | `running` \| `idle` \| `down` | |
| alarms_today | integer | alarms since 00:00 UTC today |

### Alarm
| field | type | notes |
|---|---|---|
| id | integer | |
| device_id | integer | |
| severity | `critical` \| `major` \| `minor` \| `info` | |
| code | string | e.g. `E900` |
| message | string | |
| created_at | datetime | |
| acknowledged_at | datetime \| null | |

### AlarmStats
| field | type | notes |
|---|---|---|
| device_id | integer | |
| window_hours | integer | the `hours` query value |
| total | integer | alarms in the window |
| by_severity | object | `{critical, major, minor, info}`, each an integer (0 when none) |
| hourly | `{hour, count}[]` | exactly `window_hours` items, oldest first |

### TimelinePoint
| field | type | notes |
|---|---|---|
| hour | datetime | start of the hour bucket |
| count | integer | alarms across all devices in that hour |

## Endpoints

### `GET /healthz`
`{"status": "ok"}`

### `GET /api/devices`
`Device[]`, ordered by id.

### `GET /api/devices/{id}`
`Device`. 404 `DEVICE_NOT_FOUND`.

### `GET /api/devices/{id}/alarms`
| query | type | default | notes |
|---|---|---|---|
| limit | integer 1–500 | 50 | |
| severity | severity | — | filter |

`Alarm[]`, newest first. 404 `DEVICE_NOT_FOUND`, 422 `VALIDATION_ERROR`.

### `GET /api/devices/{id}/alarm-stats`
| query | type | default |
|---|---|---|
| hours | integer 1–168 | 24 |

`AlarmStats` for alarms with `created_at` in the last `hours` hours. 404 `DEVICE_NOT_FOUND`, 422 `VALIDATION_ERROR`.

### `GET /api/alarms/timeline`
| query | type | default |
|---|---|---|
| hours | integer 1–168 | 24 |

`TimelinePoint[]` with exactly `hours` items, oldest first; the last item is the current hour.
