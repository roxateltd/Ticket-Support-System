# API Response Standards & Error Handling

## Response Format Standards

All API responses follow consistent JSON structures for better frontend integration.

### Success Response Structure

#### Single Object Response
```json
{
  "id": "uuid-string",
  "field1": "value1",
  "field2": "value2",
  "created_at": "2025-12-20T10:00:00Z",
  "updated_at": "2025-12-20T10:00:00Z"
}
```

#### List Response with Pagination
```json
{
  "items": [
    {
      "id": "uuid-string",
      "field1": "value1",
      "field2": "value2",
      "created_at": "2025-12-20T10:00:00Z",
      "updated_at": "2025-12-20T10:00:00Z"
    }
  ],
  "total": 150,
  "skip": 0,
  "limit": 100
}
```

#### Statistics/Aggregation Response
```json
{
  "total_count": 150,
  "active_count": 145,
  "categories": {
    "category1": 50,
    "category2": 95
  },
  "timestamp": "2025-12-20T10:00:00Z"
}
```

### Error Response Structure

All error responses follow this standard format:

```json
{
  "detail": "Error message description",
  "type": "error_type",
  "timestamp": "2025-12-20T10:00:00Z"
}
```

#### Validation Error Response
```json
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "value is not a valid email address",
      "type": "value_error.email"
    }
  ],
  "type": "validation_error",
  "timestamp": "2025-12-20T10:00:00Z"
}
```

## HTTP Status Codes

| Code | Meaning | Usage |
|------|---------|-------|
| 200 | OK | Successful GET, PUT, DELETE |
| 201 | Created | Successful POST |
| 400 | Bad Request | Invalid request data |
| 401 | Unauthorized | Missing/invalid authentication |
| 403 | Forbidden | Insufficient permissions |
| 404 | Not Found | Resource not found |
| 422 | Unprocessable Entity | Validation errors |
| 429 | Too Many Requests | Rate limit exceeded |
| 500 | Internal Server Error | Server error |
| 503 | Service Unavailable | Database/health check failures |

## Common Error Types

### Authentication Errors
- `invalid_credentials`: Username/password incorrect
- `inactive_user`: User account is deactivated
- `token_expired`: JWT token has expired
- `invalid_token`: JWT token is malformed

### Authorization Errors
- `insufficient_permissions`: User lacks required role
- `admin_required`: Admin role required for this action
- `hr_required`: HR role required for this action

### Validation Errors
- `field_required`: Required field is missing
- `invalid_format`: Field format is incorrect
- `duplicate_value`: Unique constraint violation
- `invalid_reference`: Referenced resource doesn't exist

### Business Logic Errors
- `employee_not_found`: Employee doesn't exist
- `ticket_not_found`: Ticket doesn't exist
- `invalid_status_transition`: Ticket status change not allowed

## Rate Limiting

- **Limit**: 100 requests per minute per IP
- **Headers**: Standard rate limit headers included
- **Response**: 429 status with retry-after header

## Pagination Standards

### Query Parameters
- `skip`: Number of items to skip (default: 0)
- `limit`: Maximum items to return (default: 100, max: 100)

### Response Fields
- `items`: Array of result objects
- `total`: Total number of items available
- `skip`: Number of items skipped
- `limit`: Limit used for this request

## Data Types & Formats

### UUID
- Format: RFC 4122 UUID v4
- Example: `550e8400-e29b-41d4-a716-446655440000`

### Date
- Format: ISO 8601 (YYYY-MM-DD)
- Example: `2025-12-20`

### DateTime
- Format: ISO 8601 with timezone (UTC)
- Example: `2025-12-20T10:30:45Z`

### Email
- RFC 5322 compliant
- Example: `user@company.com`

### Phone
- String format (validation may vary by region)
- Example: `+1-555-123-4567`

## Field Naming Conventions

- **snake_case**: All field names use snake_case
- **Boolean fields**: Use `is_` prefix (e.g., `is_active`, `is_deleted`)
- **Foreign keys**: Use `_{table}_id` suffix
- **Timestamps**: Use `_at` suffix (e.g., `created_at`, `updated_at`)

## Required vs Optional Fields

### In Request Bodies
- Required fields are validated and will return 422 if missing
- Optional fields use `Optional[T]` type hints
- Default values are applied when fields are omitted

### In Response Bodies
- All fields are included unless explicitly documented otherwise
- Null values are preserved (not omitted)
- Timestamps are always in UTC

## Versioning

- API version included in response metadata
- Breaking changes will increment major version
- Current version: `1.0.0`

## Content Types

- **Request**: `application/json` for JSON bodies
- **Response**: `application/json` for all responses
- **File uploads**: Not currently supported (future enhancement)

## CORS Configuration

- Origins: Configurable via environment variables
- Default: `http://localhost:3000`, `http://localhost:8080`
- Methods: `GET`, `POST`, `PUT`, `DELETE`, `OPTIONS`
- Headers: `*` (all allowed)
- Credentials: Supported

## Security Headers

All responses include security headers:
- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `X-XSS-Protection: 1; mode=block`
- `Strict-Transport-Security: max-age=31536000; includeSubDomains`
- `Content-Security-Policy: default-src 'self'`
- `Referrer-Policy: strict-origin-when-cross-origin`