#!/usr/bin/env python3
"""
Analytics SDK v1.0.0
A simulated Python SDK for a cloud-based data analytics platform.

Provides 6 core API interfaces:
  1. authenticate()      - API key authentication
  2. get_datasets()      - List available datasets
  3. get_dataset()       - Get dataset details
  4. query_data()        - Execute data queries
  5. export_report()     - Export analysis reports
  6. get_usage()         - Get API usage statistics

Usage:
    from analytics_sdk import AnalyticsClient

    client = AnalyticsClient(api_key="your-api-key")
    datasets = client.get_datasets(limit=10)
    results = client.query_data(dataset_id="ds_001", query="SELECT * FROM users")
"""

import json
import time
import hashlib
from datetime import datetime
from typing import Optional, Dict, List, Any, Union


# =============================================================================
# Error Codes
# =============================================================================

class AnalyticsError(Exception):
    """Base exception for all SDK errors."""
    def __init__(self, code: str, message: str, details: Optional[Dict] = None):
        self.code = code
        self.message = message
        self.details = details or {}
        super().__init__(f"[{code}] {message}")


class AuthenticationError(AnalyticsError):
    """Raised when authentication fails."""
    pass


class NotFoundError(AnalyticsError):
    """Raised when a requested resource is not found."""
    pass


class ValidationError(AnalyticsError):
    """Raised when request parameters are invalid."""
    pass


class RateLimitError(AnalyticsError):
    """Raised when API rate limit is exceeded."""
    pass


class ServerError(AnalyticsError):
    """Raised for server-side errors."""
    pass


# Error code registry
ERROR_CODES = {
    "AUTH_001": "Invalid API key",
    "AUTH_002": "API key expired",
    "AUTH_003": "Insufficient permissions",
    "AUTH_004": "Authentication required",
    "VAL_001": "Missing required parameter",
    "VAL_002": "Invalid parameter value",
    "VAL_003": "Parameter out of range",
    "VAL_004": "Invalid query syntax",
    "NF_001": "Dataset not found",
    "NF_002": "Report not found",
    "NF_003": "User not found",
    "RL_001": "Rate limit exceeded",
    "RL_002": "Daily quota exceeded",
    "SRV_001": "Internal server error",
    "SRV_002": "Service temporarily unavailable",
    "SRV_003": "Query timeout",
}


# =============================================================================
# Simulated Data Store (for demonstration)
# =============================================================================

class _SimulatedStore:
    """In-memory data store simulating backend responses."""

    DATASETS = [
        {
            "id": "ds_001",
            "name": "User Analytics",
            "description": "User behavior and engagement metrics",
            "records": 1250000,
            "created_at": "2026-01-15T08:30:00Z",
            "updated_at": "2026-12-15T06:00:00Z",
            "schema": {
                "user_id": "string",
                "event_type": "string",
                "timestamp": "datetime",
                "session_duration": "float",
                "page_views": "int"
            }
        },
        {
            "id": "ds_002",
            "name": "Sales Transactions",
            "description": "E-commerce transaction records",
            "records": 3400000,
            "created_at": "2026-02-20T10:00:00Z",
            "updated_at": "2026-12-15T05:30:00Z",
            "schema": {
                "transaction_id": "string",
                "user_id": "string",
                "amount": "float",
                "currency": "string",
                "status": "string",
                "created_at": "datetime"
            }
        },
        {
            "id": "ds_003",
            "name": "Product Inventory",
            "description": "Real-time product stock levels",
            "records": 85000,
            "created_at": "2026-03-10T14:15:00Z",
            "updated_at": "2026-12-15T06:04:00Z",
            "schema": {
                "product_id": "string",
                "sku": "string",
                "stock_level": "int",
                "warehouse": "string",
                "last_restocked": "datetime"
            }
        },
        {
            "id": "ds_004",
            "name": "Marketing Campaigns",
            "description": "Campaign performance and attribution data",
            "records": 520000,
            "created_at": "2026-04-05T09:45:00Z",
            "updated_at": "2026-12-14T22:00:00Z",
            "schema": {
                "campaign_id": "string",
                "channel": "string",
                "impressions": "int",
                "clicks": "int",
                "conversions": "int",
                "spend": "float"
            }
        },
        {
            "id": "ds_005",
            "name": "Customer Support",
            "description": "Support ticket and resolution metrics",
            "records": 180000,
            "created_at": "2026-05-12T11:20:00Z",
            "updated_at": "2026-12-15T04:15:00Z",
            "schema": {
                "ticket_id": "string",
                "priority": "string",
                "status": "string",
                "resolution_time_hours": "float",
                "satisfaction_score": "int"
            }
        }
    ]

    REPORTS = {
        "rpt_001": {"name": "Weekly Sales Summary", "format": "pdf", "size_kb": 2048},
        "rpt_002": {"name": "User Engagement Report", "format": "csv", "size_kb": 5120},
        "rpt_003": {"name": "Inventory Status", "format": "xlsx", "size_kb": 1024},
    }

    USAGE = {
        "requests_today": 1247,
        "requests_month": 38920,
        "daily_limit": 10000,
        "monthly_limit": 500000,
        "last_reset": "2026-12-15T00:00:00Z",
    }

    @classmethod
    def get_dataset(cls, dataset_id: str) -> Optional[Dict]:
        for ds in cls.DATASETS:
            if ds["id"] == dataset_id:
                return ds
        return None

    @classmethod
    def simulate_query(cls, dataset_id: str, query: str, limit: int) -> Dict:
        ds = cls.get_dataset(dataset_id)
        if not ds:
            raise NotFoundError("NF_001", "Dataset not found", {"dataset_id": dataset_id})

        # Simulate query results
        rows = []
        for i in range(min(limit, 100)):
            rows.append({
                "row_id": i + 1,
                "dataset_id": dataset_id,
                "value": round(hash(f"{dataset_id}_{i}") % 10000 / 100, 2),
                "timestamp": datetime.now().isoformat()
            })

        return {
            "query_id": f"q_{hashlib.md5(query.encode()).hexdigest()[:12]}",
            "dataset_id": dataset_id,
            "query": query,
            "rows_returned": len(rows),
            "total_rows": ds["records"],
            "execution_time_ms": round(hash(f"{dataset_id}_{query}") % 500 + 50, 1),
            "data": rows
        }


# =============================================================================
# Main Client Class
# =============================================================================

class AnalyticsClient:
    """
    Client for the Analytics Platform API.

    Provides 6 core interfaces for data analytics operations.

    Attributes:
        api_key (str): The API key for authentication.
        base_url (str): The API base URL.
        timeout (int): Request timeout in seconds.

    Example:
        >>> client = AnalyticsClient(api_key="sk-abc123")
        >>> datasets = client.get_datasets()
        >>> print(datasets["datasets"])
    """

    def __init__(
        self,
        api_key: str,
        base_url: str = "https://api.analytics-platform.com/v1",
        timeout: int = 30
    ):
        """
        Initialize the AnalyticsClient.

        Args:
            api_key (str): Your API key. Required for all authenticated endpoints.
            base_url (str): The API base URL. Defaults to production endpoint.
            timeout (int): Request timeout in seconds. Defaults to 30.

        Raises:
            ValidationError: If api_key is empty or None.

        Example:
            >>> client = AnalyticsClient(api_key="sk-abc123xyz")
            >>> client.base_url
            'https://api.analytics-platform.com/v1'
        """
        if not api_key:
            raise ValidationError("VAL_001", "Missing required parameter: api_key")

        self.api_key = api_key
        self.base_url = base_url
        self.timeout = timeout
        self._authenticated = False
        self._auth_token: Optional[str] = None
        self._request_count = 0

    def _validate_auth(self) -> None:
        """Validate authentication before making API calls."""
        if not self._authenticated:
            raise AuthenticationError("AUTH_004", "Authentication required. Call authenticate() first.")

    def _check_rate_limit(self) -> None:
        """Check if rate limit has been exceeded."""
        usage = _SimulatedStore.USAGE
        if self._request_count >= usage["daily_limit"]:
            raise RateLimitError("RL_001", "Rate limit exceeded", {
                "daily_limit": usage["daily_limit"],
                "requests_made": self._request_count
            })

    def _increment_request(self) -> None:
        """Increment the request counter."""
        self._request_count += 1

    # -------------------------------------------------------------------------
    # API 1: authenticate
    # -------------------------------------------------------------------------

    def authenticate(self) -> Dict[str, Any]:
        """
        Authenticate with the Analytics Platform using an API key.

        Validates the API key and returns an authentication token.
        This token must be used for all subsequent API calls.

        Returns:
            dict: Authentication result containing:
                - token (str): JWT authentication token
                - token_type (str): Token type ("Bearer")
                - expires_in (int): Token validity in seconds (3600)
                - account_id (str): Your account identifier
                - permissions (list): List of granted permissions

        Raises:
            AuthenticationError: If the API key is invalid or expired.
            ValidationError: If api_key was not set during initialization.

        Error Codes:
            AUTH_001: Invalid API key format
            AUTH_002: API key has expired
            AUTH_003: Insufficient permissions for this account

        Example:
            >>> client = AnalyticsClient(api_key="sk-abc123xyz")
            >>> auth = client.authenticate()
            >>> print(auth["token"])
            'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...'
            >>> print(auth["expires_in"])
            3600
        """
        # Simulate API key validation
        if not self.api_key.startswith("sk-") or len(self.api_key) < 10:
            raise AuthenticationError(
                "AUTH_001", "Invalid API key format. Keys must start with 'sk-' and be at least 10 characters."
            )

        # Simulate token generation
        token_hash = hashlib.sha256(self.api_key.encode()).hexdigest()[:32]
        self._auth_token = f"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.{token_hash}"
        self._authenticated = True

        return {
            "token": self._auth_token,
            "token_type": "Bearer",
            "expires_in": 3600,
            "account_id": f"acc_{token_hash[:8]}",
            "permissions": ["datasets:read", "datasets:write", "query:execute", "reports:export"],
            "authenticated_at": datetime.now().isoformat()
        }

    # -------------------------------------------------------------------------
    # API 2: get_datasets
    # -------------------------------------------------------------------------

    def get_datasets(
        self,
        limit: int = 20,
        offset: int = 0,
        sort_by: str = "created_at",
        sort_order: str = "desc",
        search: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        List available datasets in your account.

        Returns a paginated list of datasets with metadata including
        record counts, schema, and timestamps.

        Args:
            limit (int, optional): Maximum number of datasets to return. Defaults to 20. Range: 1-100.
            offset (int, optional): Number of datasets to skip. Defaults to 0.
            sort_by (str, optional): Field to sort by. Options: "created_at", "updated_at", "name", "records". Defaults to "created_at".
            sort_order (str, optional): Sort order. Options: "asc", "desc". Defaults to "desc".
            search (str, optional): Filter datasets by name or description substring. Case-insensitive.

        Returns:
            dict: Dataset list containing:
                - datasets (list): Array of dataset objects
                - total (int): Total number of datasets
                - limit (int): Requested limit
                - offset (int): Requested offset
                - has_more (bool): Whether more datasets are available

        Raises:
            AuthenticationError: If not authenticated.
            ValidationError: If limit is out of range or sort_by is invalid.
            RateLimitError: If daily request quota exceeded.

        Error Codes:
            AUTH_004: Authentication required
            VAL_001: Missing required parameter
            VAL_003: Parameter out of range (limit must be 1-100)
            RL_001: Rate limit exceeded

        Example:
            >>> client.authenticate()
            >>> datasets = client.get_datasets(limit=5, sort_by="records", sort_order="desc")
            >>> for ds in datasets["datasets"]:
            ...     print(f'{ds["name"]}: {ds["records"]:,} records')
            Sales Transactions: 3,400,000 records
            User Analytics: 1,250,000 records
        """
        self._validate_auth()
        self._check_rate_limit()
        self._increment_request()

        # Validate parameters
        if not 1 <= limit <= 100:
            raise ValidationError("VAL_003", "Parameter out of range: limit must be between 1 and 100", {
                "parameter": "limit", "value": limit, "min": 1, "max": 100
            })

        valid_sort_fields = ["created_at", "updated_at", "name", "records"]
        if sort_by not in valid_sort_fields:
            raise ValidationError("VAL_002", f"Invalid sort_by value. Must be one of: {', '.join(valid_sort_fields)}")

        valid_sort_orders = ["asc", "desc"]
        if sort_order not in valid_sort_orders:
            raise ValidationError("VAL_002", f"Invalid sort_order value. Must be one of: {', '.join(valid_sort_orders)}")

        # Filter and sort datasets
        datasets = list(_SimulatedStore.DATASETS)

        if search:
            search_lower = search.lower()
            datasets = [
                ds for ds in datasets
                if search_lower in ds["name"].lower() or search_lower in ds["description"].lower()
            ]

        reverse = (sort_order == "desc")
        datasets.sort(key=lambda x: x[sort_by], reverse=reverse)

        # Paginate
        total = len(datasets)
        paginated = datasets[offset:offset + limit]
        has_more = (offset + limit) < total

        return {
            "datasets": paginated,
            "total": total,
            "limit": limit,
            "offset": offset,
            "has_more": has_more
        }

    # -------------------------------------------------------------------------
    # API 3: get_dataset
    # -------------------------------------------------------------------------

    def get_dataset(self, dataset_id: str) -> Dict[str, Any]:
        """
        Get detailed information about a specific dataset.

        Returns the full schema, record count, and metadata for a single dataset.

        Args:
            dataset_id (str): The unique identifier of the dataset. Format: "ds_XXX".

        Returns:
            dict: Dataset details containing:
                - id (str): Dataset ID
                - name (str): Dataset name
                - description (str): Dataset description
                - records (int): Total number of records
                - created_at (str): ISO 8601 creation timestamp
                - updated_at (str): ISO 8601 last update timestamp
                - schema (dict): Field name to type mapping
                - schema_fields (int): Number of fields in the schema

        Raises:
            AuthenticationError: If not authenticated.
            NotFoundError: If the dataset does not exist.
            RateLimitError: If daily request quota exceeded.

        Error Codes:
            AUTH_004: Authentication required
            NF_001: Dataset not found
            RL_001: Rate limit exceeded

        Example:
            >>> client.authenticate()
            >>> ds = client.get_dataset("ds_001")
            >>> print(ds["name"])
            'User Analytics'
            >>> print(ds["schema"])
            {'user_id': 'string', 'event_type': 'string', ...}
        """
        self._validate_auth()
        self._check_rate_limit()
        self._increment_request()

        if not dataset_id or not isinstance(dataset_id, str):
            raise ValidationError("VAL_001", "Missing required parameter: dataset_id")

        dataset = _SimulatedStore.get_dataset(dataset_id)
        if not dataset:
            raise NotFoundError("NF_001", "Dataset not found", {"dataset_id": dataset_id})

        return {
            **dataset,
            "schema_fields": len(dataset["schema"])
        }

    # -------------------------------------------------------------------------
    # API 4: query_data
    # -------------------------------------------------------------------------

    def query_data(
        self,
        dataset_id: str,
        query: str,
        limit: int = 100,
        timeout: int = 30
    ) -> Dict[str, Any]:
        """
        Execute a data query against a dataset.

        Runs a SQL-like query and returns matching rows with metadata
        about execution time and result count.

        Args:
            dataset_id (str): The dataset to query. Format: "ds_XXX".
            query (str): The query string. Supports SELECT, WHERE, ORDER BY clauses.
            limit (int, optional): Maximum rows to return. Defaults to 100. Range: 1-10000.
            timeout (int, optional): Query timeout in seconds. Defaults to 30. Range: 1-300.

        Returns:
            dict: Query result containing:
                - query_id (str): Unique query identifier
                - dataset_id (str): Dataset queried
                - query (str): The executed query
                - rows_returned (int): Number of rows in the result
                - total_rows (int): Total matching rows in the dataset
                - execution_time_ms (float): Query execution time in milliseconds
                - data (list): Array of result rows

        Raises:
            AuthenticationError: If not authenticated.
            NotFoundError: If the dataset does not exist.
            ValidationError: If query syntax is invalid or parameters are out of range.
            ServerError: If the query times out.
            RateLimitError: If daily request quota exceeded.

        Error Codes:
            AUTH_004: Authentication required
            NF_001: Dataset not found
            VAL_001: Missing required parameter (dataset_id or query)
            VAL_004: Invalid query syntax
            SRV_003: Query timeout
            RL_001: Rate limit exceeded

        Example:
            >>> client.authenticate()
            >>> result = client.query_data(
            ...     dataset_id="ds_001",
            ...     query="SELECT * FROM users WHERE session_duration > 60",
            ...     limit=50
            ... )
            >>> print(f'Query executed in {result["execution_time_ms"]}ms')
            >>> print(f'Returned {result["rows_returned"]} rows')
        """
        self._validate_auth()
        self._check_rate_limit()
        self._increment_request()

        if not dataset_id:
            raise ValidationError("VAL_001", "Missing required parameter: dataset_id")
        if not query:
            raise ValidationError("VAL_001", "Missing required parameter: query")

        if not 1 <= limit <= 10000:
            raise ValidationError("VAL_003", "Parameter out of range: limit must be between 1 and 10000", {
                "parameter": "limit", "value": limit
            })

        if not 1 <= timeout <= 300:
            raise ValidationError("VAL_003", "Parameter out of range: timeout must be between 1 and 300", {
                "parameter": "timeout", "value": timeout
            })

        # Basic query validation
        query_upper = query.strip().upper()
        if not query_upper.startswith("SELECT"):
            raise ValidationError("VAL_004", "Invalid query syntax. Only SELECT queries are supported.", {
                "query": query
            })

        return _SimulatedStore.simulate_query(dataset_id, query, limit)

    # -------------------------------------------------------------------------
    # API 5: export_report
    # -------------------------------------------------------------------------

    def export_report(
        self,
        dataset_id: str,
        report_type: str = "summary",
        format: str = "pdf",
        include_charts: bool = True,
        date_range: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """
        Export an analysis report for a dataset.

        Generates and returns a downloadable report in the specified format.

        Args:
            dataset_id (str): The dataset to generate the report for. Format: "ds_XXX".
            report_type (str, optional): Type of report. Options: "summary", "detailed", "trend". Defaults to "summary".
            format (str, optional): Output format. Options: "pdf", "csv", "xlsx", "json". Defaults to "pdf".
            include_charts (bool, optional): Include visualizations in the report. Defaults to True.
            date_range (dict, optional): Date range filter with "start" and "end" keys (ISO 8601 dates).

        Returns:
            dict: Export result containing:
                - report_id (str): Unique report identifier
                - dataset_id (str): Dataset used
                - report_type (str): Report type generated
                - format (str): Output format
                - download_url (str): Temporary download URL (valid 1 hour)
                - file_size_kb (int): Estimated file size in KB
                - status (str): Export status ("completed" or "processing")
                - created_at (str): ISO 8601 timestamp

        Raises:
            AuthenticationError: If not authenticated.
            NotFoundError: If the dataset does not exist.
            ValidationError: If format or report_type is invalid.
            RateLimitError: If daily request quota exceeded.

        Error Codes:
            AUTH_004: Authentication required
            NF_001: Dataset not found
            VAL_002: Invalid parameter value (format/report_type)
            RL_001: Rate limit exceeded

        Example:
            >>> client.authenticate()
            >>> report = client.export_report(
            ...     dataset_id="ds_002",
            ...     report_type="trend",
            ...     format="pdf",
            ...     include_charts=True
            ... )
            >>> print(f'Report ID: {report["report_id"]}')
            >>> print(f'Download: {report["download_url"]}')
        """
        self._validate_auth()
        self._check_rate_limit()
        self._increment_request()

        if not dataset_id:
            raise ValidationError("VAL_001", "Missing required parameter: dataset_id")

        valid_formats = ["pdf", "csv", "xlsx", "json"]
        if format not in valid_formats:
            raise ValidationError("VAL_002", f"Invalid format. Must be one of: {', '.join(valid_formats)}")

        valid_report_types = ["summary", "detailed", "trend"]
        if report_type not in valid_report_types:
            raise ValidationError("VAL_002", f"Invalid report_type. Must be one of: {', '.join(valid_report_types)}")

        dataset = _SimulatedStore.get_dataset(dataset_id)
        if not dataset:
            raise NotFoundError("NF_001", "Dataset not found", {"dataset_id": dataset_id})

        # Simulate report generation
        report_id = f"rpt_{hashlib.md5(f'{dataset_id}_{report_type}_{format}'.encode()).hexdigest()[:8]}"
        base_size = {"pdf": 2048, "csv": 5120, "xlsx": 1024, "json": 256}
        size = base_size.get(format, 1024)
        if include_charts:
            size += 1024

        return {
            "report_id": report_id,
            "dataset_id": dataset_id,
            "report_type": report_type,
            "format": format,
            "download_url": f"{self.base_url}/reports/{report_id}/download",
            "file_size_kb": size,
            "status": "completed",
            "include_charts": include_charts,
            "created_at": datetime.now().isoformat()
        }

    # -------------------------------------------------------------------------
    # API 6: get_usage
    # -------------------------------------------------------------------------

    def get_usage(
        self,
        period: str = "daily"
    ) -> Dict[str, Any]:
        """
        Get API usage statistics for your account.

        Returns current usage metrics including request counts and quota limits.

        Args:
            period (str, optional): Usage period. Options: "daily", "monthly". Defaults to "daily".

        Returns:
            dict: Usage statistics containing:
                - requests_made (int): Number of requests in the period
                - requests_limit (int): Maximum requests allowed in the period
                - requests_remaining (int): Remaining requests in the period
                - usage_percent (float): Percentage of quota used
                - last_reset (str): ISO 8601 timestamp of last quota reset
                - next_reset (str): ISO 8601 timestamp of next quota reset
                - period (str): The requested period

        Raises:
            AuthenticationError: If not authenticated.
            ValidationError: If period is invalid.
            RateLimitError: If daily request quota exceeded.

        Error Codes:
            AUTH_004: Authentication required
            VAL_002: Invalid period value
            RL_001: Rate limit exceeded
            RL_002: Daily quota exceeded

        Example:
            >>> client.authenticate()
            >>> usage = client.get_usage(period="monthly")
            >>> print(f'Used {usage["requests_made"]:,} of {usage["requests_limit"]:,} monthly requests')
            >>> print(f'{usage["requests_remaining"]:,} requests remaining')
        """
        self._validate_auth()
        self._check_rate_limit()
        self._increment_request()

        valid_periods = ["daily", "monthly"]
        if period not in valid_periods:
            raise ValidationError("VAL_002", f"Invalid period. Must be one of: {', '.join(valid_periods)}")

        usage = _SimulatedStore.USAGE.copy()

        if period == "daily":
            requests_made = usage["requests_today"] + self._request_count
            requests_limit = usage["daily_limit"]
            next_reset = datetime.now().replace(hour=0, minute=0, second=0).isoformat()
        else:  # monthly
            requests_made = usage["requests_month"] + self._request_count
            requests_limit = usage["monthly_limit"]
            next_reset = datetime.now().replace(day=1, month=(datetime.now().month % 12) + 1,
                                                 hour=0, minute=0, second=0).isoformat()

        requests_remaining = max(0, requests_limit - requests_made)
        usage_percent = round((requests_made / requests_limit) * 100, 2)

        return {
            "requests_made": requests_made,
            "requests_limit": requests_limit,
            "requests_remaining": requests_remaining,
            "usage_percent": usage_percent,
            "last_reset": usage["last_reset"],
            "next_reset": next_reset,
            "period": period
        }

    # -------------------------------------------------------------------------
    # Helper Methods
    # -------------------------------------------------------------------------

    def reset_request_count(self) -> None:
        """Reset the internal request counter (useful for testing)."""
        self._request_count = 0

    def get_error_codes(self) -> Dict[str, str]:
        """
        Get all available error codes and their descriptions.

        Returns:
            dict: Mapping of error code to description.

        Example:
            >>> codes = client.get_error_codes()
            >>> print(codes["AUTH_001"])
            'Invalid API key'
        """
        return dict(ERROR_CODES)
