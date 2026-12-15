# Analytics SDK Developer Manual

> **Version:** 1.0.0
> **Language:** Python 3.8+
> **Base URL:** `https://api.analytics-platform.com/v1`
> **Last Updated:** 2026-12-15

---

## Table of Contents

1. [Overview](#1-overview)
2. [Installation](#2-installation)
3. [Authentication](#3-authentication)
4. [API Reference](#4-api-reference)
   - [4.1 authenticate()](#41-authenticate)
   - [4.2 get_datasets()](#42-get_datasets)
   - [4.3 get_dataset()](#43-get_dataset)
   - [4.4 query_data()](#44-query_data)
   - [4.5 export_report()](#45-export_report)
   - [4.6 get_usage()](#46-get_usage)
5. [Error Handling](#5-error-handling)
6. [Rate Limiting](#6-rate-limiting)
7. [Examples](#7-examples)
8. [Changelog](#8-changelog)

---

## 1. Overview

The **Analytics SDK** provides a Python interface to the Analytics Platform, a cloud-based data analytics service. It exposes 6 core API interfaces for dataset management, data querying, report generation, and usage monitoring.

### Key Features

- **6 Core APIs**: Authentication, dataset listing, dataset details, data queries, report export, usage stats
- **Type Hints**: Full type annotations for IDE autocomplete
- **Exception Hierarchy**: Structured error handling with typed exceptions
- **Rate Limiting**: Built-in quota tracking and enforcement
- **Pagination**: Support for large dataset lists with offset/limit

### Supported Python Versions

| Version | Status |
|---------|--------|
| 3.8 | ✅ Supported |
| 3.9 | ✅ Supported |
| 3.10 | ✅ Supported |
| 3.11 | ✅ Supported |
| 3.12 | ✅ Supported |

---

## 2. Installation

### From Source

```bash
# Clone the repository
git clone https://github.com/your-org/analytics-sdk-python.git
cd analytics-sdk-python

# Install
pip install -e .
```

### Direct Import

```python
# Copy the analytics_sdk.py file to your project
from analytics_sdk import AnalyticsClient
```

### Dependencies

The SDK has **zero external dependencies** — it uses only the Python standard library.

---

## 3. Authentication

All API calls (except initialization) require authentication via an API key.

### Getting an API Key

1. Log in to the [Analytics Platform Dashboard](https://dashboard.analytics-platform.com)
2. Navigate to **Settings → API Keys**
3. Click **Generate New Key**
4. Copy and securely store your key (format: `sk-xxxxxxxxxxxxxxxx`)

### Usage

```python
from analytics_sdk import AnalyticsClient

# Initialize the client
client = AnalyticsClient(
    api_key="sk-xxxxxxxxxxxxxxxx",
    base_url="https://api.analytics-platform.com/v1",  # optional
    timeout=30  # optional, in seconds
)

# Authenticate
auth = client.authenticate()
print(auth["token"])  # JWT token
print(auth["expires_in"])  # 3600 seconds
```

### Authentication Response

| Field | Type | Description |
|-------|------|-------------|
| `token` | str | JWT authentication token |
| `token_type` | str | Token type (`"Bearer"`) |
| `expires_in` | int | Token validity in seconds |
| `account_id` | str | Your account identifier |
| `permissions` | list | Granted permissions |

---

## 4. API Reference

### 4.1 authenticate()

Authenticate with the Analytics Platform using an API key.

**Signature:**
```python
def authenticate(self) -> Dict[str, Any]
```

**Description:** Validates the API key and returns a JWT authentication token. This token is used internally for all subsequent API calls.

**Returns:** Authentication result dict (see above).

**Raises:**
- `AuthenticationError` — Invalid or expired API key
- `ValidationError` — Empty api_key

**Error Codes:** `AUTH_001`, `AUTH_002`, `AUTH_003`

**Example:**
```python
client = AnalyticsClient(api_key="sk-abc123xyz")
auth = client.authenticate()
# Token is now cached internally for subsequent calls
```

---

### 4.2 get_datasets()

List available datasets in your account.

**Signature:**
```python
def get_datasets(
    self,
    limit: int = 20,
    offset: int = 0,
    sort_by: str = "created_at",
    sort_order: str = "desc",
    search: Optional[str] = None
) -> Dict[str, Any]
```

**Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `limit` | int | No | 20 | Max datasets to return (1–100) |
| `offset` | int | No | 0 | Number of datasets to skip |
| `sort_by` | str | No | `"created_at"` | Sort field: `created_at`, `updated_at`, `name`, `records` |
| `sort_order` | str | No | `"desc"` | Sort order: `asc`, `desc` |
| `search` | str | No | `None` | Filter by name/description substring |

**Returns:**
```json
{
  "datasets": [...],
  "total": 5,
  "limit": 20,
  "offset": 0,
  "has_more": false
}
```

**Raises:**
- `AuthenticationError` — Not authenticated
- `ValidationError` — Invalid limit/sort parameters
- `RateLimitError` — Quota exceeded

**Error Codes:** `AUTH_004`, `VAL_001`, `VAL_002`, `VAL_003`, `RL_001`

**Example:**
```python
# List all datasets sorted by record count
datasets = client.get_datasets(limit=10, sort_by="records", sort_order="desc")
for ds in datasets["datasets"]:
    print(f"{ds['name']}: {ds['records']:,} records")
```

---

### 4.3 get_dataset()

Get detailed information about a specific dataset.

**Signature:**
```python
def get_dataset(self, dataset_id: str) -> Dict[str, Any]
```

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `dataset_id` | str | Yes | Dataset ID (format: `ds_XXX`) |

**Returns:**
```json
{
  "id": "ds_001",
  "name": "User Analytics",
  "description": "User behavior and engagement metrics",
  "records": 1250000,
  "created_at": "2026-01-15T08:30:00Z",
  "updated_at": "2026-12-15T06:00:00Z",
  "schema": {"user_id": "string", "event_type": "string", ...},
  "schema_fields": 5
}
```

**Raises:**
- `AuthenticationError` — Not authenticated
- `NotFoundError` — Dataset does not exist
- `ValidationError` — Missing dataset_id

**Error Codes:** `AUTH_004`, `NF_001`

**Example:**
```python
ds = client.get_dataset("ds_001")
print(ds["schema"])  # Field type mapping
```

---

### 4.4 query_data()

Execute a data query against a dataset.

**Signature:**
```python
def query_data(
    self,
    dataset_id: str,
    query: str,
    limit: int = 100,
    timeout: int = 30
) -> Dict[str, Any]
```

**Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `dataset_id` | str | Yes | — | Dataset to query (`ds_XXX`) |
| `query` | str | Yes | — | SQL-like SELECT query |
| `limit` | int | No | 100 | Max rows to return (1–10000) |
| `timeout` | int | No | 30 | Query timeout in seconds (1–300) |

**Returns:**
```json
{
  "query_id": "q_8cf3e3337477",
  "dataset_id": "ds_002",
  "query": "SELECT * FROM transactions WHERE amount > 100",
  "rows_returned": 10,
  "total_rows": 3400000,
  "execution_time_ms": 516.0,
  "data": [...]
}
```

**Raises:**
- `AuthenticationError` — Not authenticated
- `NotFoundError` — Dataset not found
- `ValidationError` — Invalid query syntax or parameters
- `ServerError` — Query timeout

**Error Codes:** `AUTH_004`, `NF_001`, `VAL_001`, `VAL_003`, `VAL_004`, `SRV_003`, `RL_001`

**Example:**
```python
result = client.query_data(
    dataset_id="ds_002",
    query="SELECT * FROM transactions WHERE amount > 100",
    limit=50
)
print(f"Query executed in {result['execution_time_ms']}ms")
print(f"Returned {result['rows_returned']} rows")
```

---

### 4.5 export_report()

Export an analysis report for a dataset.

**Signature:**
```python
def export_report(
    self,
    dataset_id: str,
    report_type: str = "summary",
    format: str = "pdf",
    include_charts: bool = True,
    date_range: Optional[Dict[str, str]] = None
) -> Dict[str, Any]
```

**Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `dataset_id` | str | Yes | — | Dataset to report on (`ds_XXX`) |
| `report_type` | str | No | `"summary"` | Report type: `summary`, `detailed`, `trend` |
| `format` | str | No | `"pdf"` | Output format: `pdf`, `csv`, `xlsx`, `json` |
| `include_charts` | bool | No | `True` | Include visualizations |
| `date_range` | dict | No | `None` | Date filter: `{"start": "2026-01-01", "end": "2026-12-31"}` |

**Returns:**
```json
{
  "report_id": "rpt_e13f6b5d",
  "dataset_id": "ds_002",
  "report_type": "trend",
  "format": "pdf",
  "download_url": "https://api.analytics-platform.com/v1/reports/rpt_e13f6b5d/download",
  "file_size_kb": 3072,
  "status": "completed",
  "include_charts": true,
  "created_at": "2026-12-15T06:05:00Z"
}
```

**Raises:**
- `AuthenticationError` — Not authenticated
- `NotFoundError` — Dataset not found
- `ValidationError` — Invalid format/report_type

**Error Codes:** `AUTH_004`, `NF_001`, `VAL_002`, `RL_001`

**Example:**
```python
report = client.export_report(
    dataset_id="ds_002",
    report_type="trend",
    format="pdf",
    include_charts=True
)
# Download the report
import urllib.request
urllib.request.urlretrieve(report["download_url"], "report.pdf")
```

---

### 4.6 get_usage()

Get API usage statistics for your account.

**Signature:**
```python
def get_usage(self, period: str = "daily") -> Dict[str, Any]
```

**Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `period` | str | No | `"daily"` | Usage period: `daily`, `monthly` |

**Returns:**
```json
{
  "requests_made": 1252,
  "requests_limit": 10000,
  "requests_remaining": 8748,
  "usage_percent": 12.52,
  "last_reset": "2026-12-15T00:00:00Z",
  "next_reset": "2026-12-16T00:00:00Z",
  "period": "daily"
}
```

**Raises:**
- `AuthenticationError` — Not authenticated
- `ValidationError` — Invalid period
- `RateLimitError` — Quota exceeded

**Error Codes:** `AUTH_004`, `VAL_002`, `RL_001`, `RL_002`

**Example:**
```python
usage = client.get_usage(period="monthly")
print(f"Used {usage['requests_made']:,} of {usage['requests_limit']:,} requests")
print(f"{usage['requests_remaining']:,} remaining")
```

---

## 5. Error Handling

The SDK uses a structured exception hierarchy for error handling.

### Exception Hierarchy

```
AnalyticsError (base)
├── AuthenticationError    # Auth failures (AUTH_*)
├── NotFoundError          # Resource not found (NF_*)
├── ValidationError        # Invalid parameters (VAL_*)
├── RateLimitError         # Quota exceeded (RL_*)
└── ServerError            # Server-side errors (SRV_*)
```

### Error Response Structure

All exceptions contain:
- `code` (str): Error code (e.g., `AUTH_001`)
- `message` (str): Human-readable description
- `details` (dict): Additional context

### Example

```python
from analytics_sdk import AnalyticsClient, AuthenticationError, NotFoundError

client = AnalyticsClient(api_key="sk-invalid")

try:
    client.authenticate()
except AuthenticationError as e:
    print(f"Auth failed: [{e.code}] {e.message}")
    # Auth failed: [AUTH_001] Invalid API key format...

try:
    client.get_dataset("ds_999")
except NotFoundError as e:
    print(f"Dataset not found: {e.details}")
    # Dataset not found: {'dataset_id': 'ds_999'}
```

### Complete Error Code Reference

| Code | Exception | Description |
|------|-----------|-------------|
| `AUTH_001` | AuthenticationError | Invalid API key |
| `AUTH_002` | AuthenticationError | API key expired |
| `AUTH_003` | AuthenticationError | Insufficient permissions |
| `AUTH_004` | AuthenticationError | Authentication required |
| `VAL_001` | ValidationError | Missing required parameter |
| `VAL_002` | ValidationError | Invalid parameter value |
| `VAL_003` | ValidationError | Parameter out of range |
| `VAL_004` | ValidationError | Invalid query syntax |
| `NF_001` | NotFoundError | Dataset not found |
| `NF_002` | NotFoundError | Report not found |
| `NF_003` | NotFoundError | User not found |
| `RL_001` | RateLimitError | Rate limit exceeded |
| `RL_002` | RateLimitError | Daily quota exceeded |
| `SRV_001` | ServerError | Internal server error |
| `SRV_002` | ServerError | Service temporarily unavailable |
| `SRV_003` | ServerError | Query timeout |

---

## 6. Rate Limiting

### Quotas

| Period | Limit | Reset |
|--------|-------|-------|
| Daily | 10,000 requests | 00:00 UTC |
| Monthly | 500,000 requests | 1st of month, 00:00 UTC |

### Best Practices

1. **Check usage regularly**: Call `get_usage()` before heavy operations
2. **Implement retry logic**: Handle `RateLimitError` with exponential backoff
3. **Batch queries**: Combine multiple queries into fewer API calls
4. **Cache results**: Store frequently accessed dataset metadata

### Retry Example

```python
import time
from analytics_sdk import RateLimitError

def query_with_retry(client, dataset_id, query, max_retries=3):
    for attempt in range(max_retries):
        try:
            return client.query_data(dataset_id, query)
        except RateLimitError:
            wait = 2 ** attempt  # Exponential backoff
            time.sleep(wait)
    raise Exception("Max retries exceeded")
```

---

## 7. Examples

### Quick Start

```python
from analytics_sdk import AnalyticsClient

# 1. Initialize and authenticate
client = AnalyticsClient(api_key="sk-your-key")
client.authenticate()

# 2. List datasets
datasets = client.get_datasets(limit=5)

# 3. Query data
result = client.query_data(
    dataset_id="ds_001",
    query="SELECT * FROM users WHERE session_duration > 60",
    limit=100
)

# 4. Export report
report = client.export_report(
    dataset_id="ds_001",
    report_type="trend",
    format="pdf"
)

# 5. Check usage
usage = client.get_usage(period="daily")
print(f"Usage: {usage['usage_percent']}%")
```

### Full Workflow

See [`demos/example_usage.py`](../demos/example_usage.py) for a complete runnable demo of all 6 APIs.

---

## 8. Changelog

### v1.0.0 (2026-12-15)

- Initial release
- 6 core API interfaces: `authenticate`, `get_datasets`, `get_dataset`, `query_data`, `export_report`, `get_usage`
- Full type hints and docstrings
- Structured exception hierarchy (5 exception types)
- Built-in rate limiting and quota tracking
- Zero external dependencies

---

*Analytics SDK v1.0.0 — Generated by Pokee | 2026-12-15*
