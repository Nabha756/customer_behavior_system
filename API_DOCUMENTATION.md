# API Documentation

Base URL: `http://localhost:5000`

## Authentication

### POST `/api/auth/register`
Register a new admin user.

### POST `/api/auth/login`
Login and receive access/refresh JWT tokens.

### POST `/api/auth/refresh`
Get new access token using refresh token.

### GET `/api/auth/me`
Get current admin profile.

### POST `/api/auth/logout`
Client-side logout endpoint.

## Activities

### POST `/api/activities`
Create activity event (requires Bearer token).

### GET `/api/activities?limit=20`
Fetch recent activity stream.

## Analytics

### GET `/api/analytics`
Overview metrics, insights, alerts, and funnel.

### GET `/api/analytics/segments`
Segment distribution output.

### GET `/api/analytics/funnel`
Funnel and drop-off metrics.

### GET `/api/analytics/revenue`
Revenue timeline aggregation.

### GET `/api/analytics/devices`
Device breakdown aggregation.

## ML and Recommendations

### POST `/api/predict`
Churn + segment prediction for a feature payload.

### GET `/api/recommendations/<user_id>`
Behavior-based user recommendations.

### GET `/api/alerts`
Alert list from alert engine.

## Utility

### GET `/api/health`
Service and Mongo configuration health.

## Socket.IO Events (`/live` namespace)

- `activity:new` - new user activity event
- `presence:update` - active users list and count
- `dashboard:refresh` - trigger dashboard reload
- `heartbeat` (client -> server) - keep user marked online
