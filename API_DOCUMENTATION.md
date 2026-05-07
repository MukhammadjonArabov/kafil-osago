# KAFIL-OSAGO API Dokumentatsiya

## Base URL

```
http://localhost:8000/api/v1/
```

## Authentication

Barcha protected endpoints JWT token talab qiladi:

```
Authorization: Bearer <access_token>
```

## Authentication Endpoints

### 1. OTP Yuborish

```http
POST /auth/send_otp/
Content-Type: application/json

{
  "phone": "+998901234567"
}
```

**Response:**
```json
{
  "detail": "OTP sent successfully",
  "expires_in": 120
}
```

### 2. OTP Tasdiqlash va Login

```http
POST /auth/verify_otp/
Content-Type: application/json

{
  "phone": "+998901234567",
  "code": "123456"
}
```

**Response:**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "id": "uuid",
    "phone": "+998901234567",
    "full_name": "Name",
    "is_phone_verified": true,
    "referral_code": "ABC12345",
    "created_at": "2024-05-07T10:00:00Z"
  }
}
```

### 3. Token Refresh

```http
POST /auth/refresh/
Content-Type: application/json

{
  "refresh": "<refresh_token>"
}
```

**Response:**
```json
{
  "access": "new_access_token",
  "refresh": "new_refresh_token"
}
```

## User Endpoints

### Get User Profile

```http
GET /users/profile/
Authorization: Bearer <access_token>
```

**Response:**
```json
{
  "id": "uuid",
  "phone": "+998901234567",
  "full_name": "User Name",
  "is_phone_verified": true,
  "referral_code": "ABC12345",
  "referred_by": null,
  "policies_count": 2,
  "referral_stats": {
    "total_referrals": 5,
    "completed_referrals": 3,
    "total_bonus": 50000
  },
  "created_at": "2024-05-07T10:00:00Z"
}
```

### Update User Profile

```http
PATCH /users/update_profile/
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "full_name": "Updated Name"
}
```

## OSAGO Policy Endpoints

### List Policies

```http
GET /policies/?status=ACTIVE&ordering=-created_at
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `status`: PENDING, CALCULATED, PAYMENT_PENDING, PAID, ACTIVE, FAILED, CANCELLED
- `ordering`: -created_at, -premium, etc.
- `page`: 1, 2, 3...

**Response:**
```json
{
  "count": 10,
  "next": "http://localhost:8000/api/v1/policies/?page=2",
  "previous": null,
  "results": [
    {
      "id": "uuid",
      "policy_number": "POL-001",
      "gov_number": "01A123BC",
      "premium": 150000,
      "status": "ACTIVE",
      "status_display": "Faol",
      "start_date": "2024-05-07",
      "end_date": "2025-05-07",
      "created_at": "2024-05-07T10:00:00Z"
    }
  ]
}
```

### Create Policy

```http
POST /policies/
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "gov_number": "01A123BC",
  "tech_passport": "AA1234567",
  "owner_name": "John Doe",
  "owner_phone": "+998901234567",
  "start_date": "2024-05-07",
  "end_date": "2025-05-07"
}
```

### Calculate Premium

```http
POST /policies/calculate_premium/
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "gov_number": "01A123BC",
  "tech_passport": "AA1234567",
  "start_date": "2024-05-07",
  "end_date": "2025-05-07"
}
```

**Response:**
```json
{
  "premium": 150000,
  "currency": "UZS",
  "start_date": "2024-05-07",
  "end_date": "2025-05-07",
  "details": {
    "base_price": 100000,
    "tax": 50000
  }
}
```

### Get Policy Details

```http
GET /policies/{id}/
Authorization: Bearer <access_token>
```

### Confirm Payment

```http
POST /policies/{id}/confirm_payment/
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "provider": "CLICK",
  "transaction_id": "TRANS-123456"
}
```

### Download PDF

```http
POST /policies/{id}/download_pdf/
Authorization: Bearer <access_token>
```

## Payment Endpoints

### List Payments

```http
GET /payments/?status=SUCCESS
Authorization: Bearer <access_token>
```

### Check Payment Status

```http
POST /payments/check_status/
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "transaction_id": "TRANS-123456"
}
```

## Referral Endpoints

### List Referrals

```http
GET /referrals/
Authorization: Bearer <access_token>
```

### Get Referral Link

```http
GET /referrals/link/
Authorization: Bearer <access_token>
```

**Response:**
```json
{
  "referral_code": "ABC12345",
  "referral_link": "http://example.com/osago?ref=ABC12345"
}
```

### Get Referral Statistics

```http
GET /referrals/stats/
Authorization: Bearer <access_token>
```

**Response:**
```json
{
  "total_referrals": 5,
  "completed_referrals": 3,
  "total_bonus": 50000
}
```

## Error Responses

### 400 Bad Request

```json
{
  "detail": "Invalid phone number format"
}
```

### 401 Unauthorized

```json
{
  "detail": "Invalid token"
}
```

### 403 Forbidden

```json
{
  "detail": "You do not have permission to perform this action"
}
```

### 404 Not Found

```json
{
  "detail": "Not found"
}
```

### 429 Too Many Requests

```json
{
  "detail": "Rate limit exceeded. Please wait before trying again."
}
```

### 500 Internal Server Error

```json
{
  "detail": "Internal server error"
}
```

## Status Codes

| Code | Meaning |
|------|---------|
| 200 | OK |
| 201 | Created |
| 204 | No Content |
| 400 | Bad Request |
| 401 | Unauthorized |
| 403 | Forbidden |
| 404 | Not Found |
| 429 | Too Many Requests |
| 500 | Internal Server Error |

## Rate Limiting

- OTP sending: 1 marta 1 minutda
- API requests: Standard rate limiting
- Payment callbacks: Unlimited

## Pagination

Default pagination size: 20 items

```http
GET /policies/?page=1&page_size=50
```

## Filtering va Search

```http
GET /policies/?status=ACTIVE&search=policy_number
GET /policies/?ordering=-premium
```

## Swagger Documentation

Barcha API endpoints Swagger'da dokumentatsiya qilingan:

```
http://localhost:8000/api/swagger/
```

ReDoc format:

```
http://localhost:8000/api/redoc/
```

## cURL Examples

### Send OTP

```bash
curl -X POST http://localhost:8000/api/v1/auth/send_otp/ \
  -H "Content-Type: application/json" \
  -d '{"phone": "+998901234567"}'
```

### Create Policy

```bash
curl -X POST http://localhost:8000/api/v1/policies/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "gov_number": "01A123BC",
    "tech_passport": "AA1234567",
    "start_date": "2024-05-07",
    "end_date": "2025-05-07"
  }'
```

## WebHook Events

### Payment Success

```json
{
  "event": "payment.success",
  "transaction_id": "TRANS-123456",
  "policy_id": "uuid",
  "amount": 150000
}
```

### Policy Created

```json
{
  "event": "policy.created",
  "policy_id": "uuid",
  "user_id": "uuid",
  "gov_number": "01A123BC"
}
```

---

**Last Updated**: May 7, 2024  
**API Version**: 1.0.0
