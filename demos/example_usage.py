#!/usr/bin/env python3
"""
Analytics SDK — Complete Example Usage
Demonstrates all 6 API interfaces with real execution.
"""

import sys
import os

# Add SDK to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "sdk"))

from analytics_sdk import AnalyticsClient, ValidationError, AuthenticationError


def main():
    print("=" * 70)
    print("Analytics SDK v1.0.0 — Complete Demo")
    print("=" * 70)
    print()

    # -------------------------------------------------------------------
    # Step 1: Initialize client
    # -------------------------------------------------------------------
    print("📦 Step 1: Initialize Client")
    print("-" * 50)
    client = AnalyticsClient(api_key="sk-demo-key-123456")
    print(f"   Client created with base_url: {client.base_url}")
    print()

    # -------------------------------------------------------------------
    # API 1: authenticate
    # -------------------------------------------------------------------
    print("🔐 API 1: authenticate()")
    print("-" * 50)
    auth = client.authenticate()
    print(f"   Token: {auth['token'][:40]}...")
    print(f"   Token Type: {auth['token_type']}")
    print(f"   Expires In: {auth['expires_in']}s")
    print(f"   Account ID: {auth['account_id']}")
    print(f"   Permissions: {', '.join(auth['permissions'])}")
    print()

    # -------------------------------------------------------------------
    # API 2: get_datasets
    # -------------------------------------------------------------------
    print("📊 API 2: get_datasets()")
    print("-" * 50)
    datasets = client.get_datasets(limit=5, sort_by="records", sort_order="desc")
    print(f"   Total Datasets: {datasets['total']}")
    print(f"   Showing: {len(datasets['datasets'])} datasets")
    for ds in datasets["datasets"]:
        print(f"   - {ds['name']}: {ds['records']:,} records")
    print()

    # -------------------------------------------------------------------
    # API 3: get_dataset
    # -------------------------------------------------------------------
    print("📋 API 3: get_dataset()")
    print("-" * 50)
    ds_detail = client.get_dataset("ds_001")
    print(f"   ID: {ds_detail['id']}")
    print(f"   Name: {ds_detail['name']}")
    print(f"   Description: {ds_detail['description']}")
    print(f"   Records: {ds_detail['records']:,}")
    print(f"   Schema Fields: {ds_detail['schema_fields']}")
    print(f"   Schema: {ds_detail['schema']}")
    print()

    # -------------------------------------------------------------------
    # API 4: query_data
    # -------------------------------------------------------------------
    print("🔍 API 4: query_data()")
    print("-" * 50)
    query_result = client.query_data(
        dataset_id="ds_002",
        query="SELECT * FROM transactions WHERE amount > 100",
        limit=10
    )
    print(f"   Query ID: {query_result['query_id']}")
    print(f"   Query: {query_result['query']}")
    print(f"   Rows Returned: {query_result['rows_returned']}")
    print(f"   Total Rows: {query_result['total_rows']:,}")
    print(f"   Execution Time: {query_result['execution_time_ms']}ms")
    print(f"   Sample Data: {query_result['data'][:3]}")
    print()

    # -------------------------------------------------------------------
    # API 5: export_report
    # -------------------------------------------------------------------
    print("📄 API 5: export_report()")
    print("-" * 50)
    report = client.export_report(
        dataset_id="ds_002",
        report_type="trend",
        format="pdf",
        include_charts=True
    )
    print(f"   Report ID: {report['report_id']}")
    print(f"   Dataset: {report['dataset_id']}")
    print(f"   Type: {report['report_type']}")
    print(f"   Format: {report['format']}")
    print(f"   File Size: {report['file_size_kb']} KB")
    print(f"   Status: {report['status']}")
    print(f"   Download URL: {report['download_url']}")
    print()

    # -------------------------------------------------------------------
    # API 6: get_usage
    # -------------------------------------------------------------------
    print("📈 API 6: get_usage()")
    print("-" * 50)
    daily_usage = client.get_usage(period="daily")
    print(f"   Period: {daily_usage['period']}")
    print(f"   Requests Made: {daily_usage['requests_made']}")
    print(f"   Requests Limit: {daily_usage['requests_limit']}")
    print(f"   Requests Remaining: {daily_usage['requests_remaining']}")
    print(f"   Usage: {daily_usage['usage_percent']}%")
    print()

    monthly_usage = client.get_usage(period="monthly")
    print(f"   Monthly Requests Made: {monthly_usage['requests_made']:,}")
    print(f"   Monthly Limit: {monthly_usage['requests_limit']:,}")
    print(f"   Monthly Remaining: {monthly_usage['requests_remaining']:,}")
    print()

    # -------------------------------------------------------------------
    # Error Handling Demo
    # -------------------------------------------------------------------
    print("⚠️  Error Handling Demo")
    print("-" * 50)

    # Demo: Invalid dataset
    try:
        client.get_dataset("ds_999")
    except Exception as e:
        print(f"   NotFoundError: [{e.code}] {e.message}")

    # Demo: Invalid query syntax
    try:
        client.query_data("ds_001", "DELETE FROM users")
    except Exception as e:
        print(f"   ValidationError: [{e.code}] {e.message}")

    # Demo: Invalid limit
    try:
        client.get_datasets(limit=500)
    except Exception as e:
        print(f"   ValidationError: [{e.code}] {e.message}")

    print()
    print("=" * 70)
    print("✅ Demo Complete!")
    print("=" * 70)


if __name__ == "__main__":
    main()
