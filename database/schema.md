# MongoDB Schema Design

## Collection: `activities`

Each document captures one user activity event.

```json
{
  "_id": "ObjectId",
  "user_id": "string",
  "action": "view|click|add_to_cart|purchase|logout",
  "page": "string",
  "device_type": "mobile|desktop|tablet|unknown",
  "location": "string",
  "session_duration": "number (seconds)",
  "purchase_amount": "number",
  "events_count": "number",
  "days_since_last_seen": "number",
  "is_bounce": "0|1",
  "timestamp": "ISODate"
}
```

## Recommended Indexes

- `timestamp` (for timeline queries)
- `user_id` (for user-wise analytics)
- Optional compound: `{ user_id: 1, timestamp: -1 }`
