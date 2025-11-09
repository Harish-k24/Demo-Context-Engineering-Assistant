# API Design Principles

## RESTful API Best Practices

### Use Proper HTTP Methods
- **GET**: Retrieve resources (idempotent, cacheable)
- **POST**: Create new resources
- **PUT**: Update entire resource
- **PATCH**: Partial update
- **DELETE**: Remove resource

### Resource Naming Conventions
- Use plural nouns: `/users` not `/user`
- Use kebab-case: `/user-profiles` not `/userProfiles`
- Nest resources logically: `/users/123/orders`
- Avoid verbs in URLs: `/users/123` not `/getUser/123`

Good examples:
```
GET    /api/v1/users          # List users
GET    /api/v1/users/123      # Get specific user
POST   /api/v1/users          # Create user
PUT    /api/v1/users/123      # Update user
DELETE /api/v1/users/123      # Delete user
GET    /api/v1/users/123/orders  # Get user's orders
```

## HTTP Status Codes

Use appropriate status codes:

### Success (2xx)
- **200 OK**: Successful GET, PUT, PATCH
- **201 Created**: Successful POST
- **204 No Content**: Successful DELETE

### Client Errors (4xx)
- **400 Bad Request**: Invalid input
- **401 Unauthorized**: Missing authentication
- **403 Forbidden**: Insufficient permissions
- **404 Not Found**: Resource doesn't exist
- **422 Unprocessable Entity**: Validation failed
- **429 Too Many Requests**: Rate limit exceeded

### Server Errors (5xx)
- **500 Internal Server Error**: Unexpected server error
- **503 Service Unavailable**: Temporary downtime

## Versioning

Always version your API:

**URL Versioning** (Recommended)
```
/api/v1/users
/api/v2/users
```

**Header Versioning**
```
Accept: application/vnd.myapi.v1+json
```

**Query Parameter** (Less common)
```
/api/users?version=1
```

## Request/Response Format

### Consistent JSON Structure

**Successful Response:**
```json
{
  "data": {
    "id": 123,
    "name": "John Doe",
    "email": "john@example.com"
  },
  "meta": {
    "timestamp": "2024-11-09T10:30:00Z"
  }
}
```

**Error Response:**
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid email format",
    "details": [
      {
        "field": "email",
        "issue": "Must be valid email address"
      }
    ]
  }
}
```

### Use camelCase for JSON
```json
{
  "firstName": "John",
  "lastName": "Doe",
  "createdAt": "2024-11-09T10:30:00Z"
}
```

## Pagination

Always paginate large result sets:

**Offset-based:**
```
GET /api/v1/users?page=2&limit=20
```

Response:
```json
{
  "data": [...],
  "pagination": {
    "page": 2,
    "limit": 20,
    "total": 150,
    "totalPages": 8
  }
}
```

**Cursor-based** (Better for real-time data):
```
GET /api/v1/users?cursor=abc123&limit=20
```

## Filtering and Sorting

### Filtering
```
GET /api/v1/users?status=active&role=admin
GET /api/v1/products?price_min=10&price_max=100
```

### Sorting
```
GET /api/v1/users?sort=created_at&order=desc
GET /api/v1/products?sort=-price  # Minus for descending
```

### Field Selection
```
GET /api/v1/users?fields=id,name,email
```

## Authentication and Security

### Use HTTPS Always
Never send credentials over HTTP.

### Authentication Methods

**Bearer Token (JWT)**
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**API Key**
```
X-API-Key: your-api-key-here
```

**OAuth 2.0**
For third-party integrations.

### Security Best Practices
- Validate all input
- Use rate limiting
- Implement CORS properly
- Sanitize error messages (don't leak sensitive info)
- Use HTTPS/TLS
- Implement request signing for sensitive operations

## Rate Limiting

Prevent abuse with rate limits:

Headers:
```
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 999
X-RateLimit-Reset: 1699531200
```

Response when limit exceeded:
```
HTTP/1.1 429 Too Many Requests
Retry-After: 3600

{
  "error": {
    "code": "RATE_LIMIT_EXCEEDED",
    "message": "Too many requests. Try again in 1 hour."
  }
}
```

## Documentation

### Use OpenAPI/Swagger
Document your API with OpenAPI specification:

```yaml
openapi: 3.0.0
info:
  title: My API
  version: 1.0.0
paths:
  /users:
    get:
      summary: List users
      parameters:
        - name: page
          in: query
          schema:
            type: integer
      responses:
        200:
          description: Success
          content:
            application/json:
              schema:
                type: array
                items:
                  $ref: '#/components/schemas/User'
```

### Provide Examples
Include request/response examples for each endpoint.

## Error Handling

### Detailed Error Messages
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Validation failed for one or more fields",
    "details": [
      {
        "field": "email",
        "error": "Email is required"
      },
      {
        "field": "password",
        "error": "Password must be at least 8 characters"
      }
    ],
    "requestId": "req_abc123",
    "timestamp": "2024-11-09T10:30:00Z"
  }
}
```

### Log Everything
Include request IDs for tracking:
```
X-Request-ID: req_abc123
```

## Caching

### Use ETags
```
Response:
ETag: "v1.2.3"

Next Request:
If-None-Match: "v1.2.3"

Response:
304 Not Modified
```

### Cache-Control Headers
```
Cache-Control: public, max-age=3600
Cache-Control: no-store  # For sensitive data
```

## Idempotency

Ensure operations can be repeated safely:

### Idempotency Keys
```
POST /api/v1/payments
Idempotency-Key: unique-key-123

{
  "amount": 100,
  "currency": "USD"
}
```

Server stores key and returns same response for duplicate requests.

## Webhooks

For event-driven architecture:

### Webhook Payload
```json
{
  "event": "user.created",
  "data": {
    "id": 123,
    "name": "John Doe"
  },
  "timestamp": "2024-11-09T10:30:00Z",
  "signature": "sha256=..."
}
```

### Verify Signatures
```python
import hmac
import hashlib

def verify_webhook(payload, signature, secret):
    expected = hmac.new(
        secret.encode(),
        payload.encode(),
        hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(signature, f"sha256={expected}")
```

## Testing

### Test Coverage
- Unit tests for business logic
- Integration tests for endpoints
- Load tests for performance
- Security tests for vulnerabilities

### Example Test
```python
def test_create_user():
    response = client.post('/api/v1/users', json={
        'name': 'John Doe',
        'email': 'john@example.com'
    })
    assert response.status_code == 201
    assert response.json()['data']['name'] == 'John Doe'
```

## Performance Optimization

### Database Queries
- Use eager loading to avoid N+1 queries
- Implement database connection pooling
- Add appropriate indexes

### Response Compression
```
Content-Encoding: gzip
```

### Async Processing
For long-running tasks:
```
POST /api/v1/reports
Response: 202 Accepted
Location: /api/v1/reports/job-123

GET /api/v1/reports/job-123
Response: {
  "status": "processing",
  "progress": 45
}
```

## Monitoring

### Metrics to Track
- Request rate
- Response time (p50, p95, p99)
- Error rate
- Uptime
- Resource usage

### Health Check Endpoint
```
GET /health

Response:
{
  "status": "healthy",
  "version": "1.2.3",
  "timestamp": "2024-11-09T10:30:00Z",
  "services": {
    "database": "up",
    "cache": "up"
  }
}
```

## Conclusion

Good API design is about consistency, clarity, and developer experience. Follow REST principles, use appropriate HTTP methods and status codes, document thoroughly, and always think about security and performance from the start.

Remember: Your API is a product. Design it with the same care you'd give to a user interface.
