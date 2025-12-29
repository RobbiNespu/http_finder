#!/usr/bin/env python3
"""
Utility script to view captured HTTP request data from the database.
"""

import sqlite3
import json
import sys
from datetime import datetime


def view_all_requests(db_path: str = "http_capture.db", limit: int = 50):
    """View all captured requests."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, timestamp, method, url, status_code, media_type, 
               request_size, response_size, duration_ms
        FROM http_requests
        ORDER BY id DESC
        LIMIT ?
    ''', (limit,))
    
    rows = cursor.fetchall()
    
    print(f"\n{'='*100}")
    print(f"Captured HTTP Requests (showing last {len(rows)} requests)")
    print(f"{'='*100}\n")
    
    for row in rows:
        req_id, timestamp, method, url, status_code, media_type, req_size, resp_size, duration = row
        print(f"ID: {req_id}")
        print(f"Time: {timestamp}")
        print(f"Method: {method}")
        print(f"URL: {url}")
        print(f"Status: {status_code}")
        print(f"Media Type: {media_type}")
        print(f"Request Size: {req_size} bytes")
        print(f"Response Size: {resp_size} bytes")
        print(f"Duration: {duration:.2f} ms")
        print("-" * 100)
    
    conn.close()


def view_request_details(db_path: str = "http_capture.db", request_id: int = None):
    """View detailed information about a specific request."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    if request_id:
        cursor.execute('SELECT * FROM http_requests WHERE id = ?', (request_id,))
    else:
        cursor.execute('SELECT * FROM http_requests ORDER BY id DESC LIMIT 1')
    
    row = cursor.fetchone()
    
    if not row:
        print("No request found.")
        conn.close()
        return
    
    # Get column names
    cursor.execute('PRAGMA table_info(http_requests)')
    columns = [col[1] for col in cursor.fetchall()]
    
    data = dict(zip(columns, row))
    
    print(f"\n{'='*100}")
    print(f"Request Details - ID: {data['id']}")
    print(f"{'='*100}\n")
    
    print(f"Timestamp: {data['timestamp']}")
    print(f"Method: {data['method']}")
    print(f"URL: {data['url']}")
    print(f"Status Code: {data['status_code']}")
    print(f"Media Type: {data['media_type']}")
    print(f"Duration: {data['duration_ms']:.2f} ms")
    print(f"Request Size: {data['request_size']} bytes")
    print(f"Response Size: {data['response_size']} bytes")
    
    print(f"\n--- Headers ---")
    headers = json.loads(data['headers']) if data['headers'] else {}
    for key, value in headers.items():
        print(f"{key}: {value}")
    
    print(f"\n--- Cookies ---")
    cookies = json.loads(data['cookies']) if data['cookies'] else {}
    if cookies:
        for key, value in cookies.items():
            print(f"{key}: {value}")
    else:
        print("No cookies")
    
    print(f"\n--- Request Body ---")
    if data['request_body']:
        body = data['request_body']
        if len(body) > 1000:
            print(body[:1000] + f"\n... (truncated, {len(body)} total characters)")
        else:
            print(body)
    else:
        print("No request body")
    
    print(f"\n--- Response Body ---")
    if data['response_body']:
        body = data['response_body']
        if len(body) > 1000:
            print(body[:1000] + f"\n... (truncated, {len(body)} total characters)")
        else:
            print(body)
    else:
        print("No response body")
    
    print(f"\n{'='*100}\n")
    
    conn.close()


def get_statistics(db_path: str = "http_capture.db"):
    """Get statistics about captured requests."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute('SELECT COUNT(*) FROM http_requests')
    total = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(DISTINCT url) FROM http_requests')
    unique_urls = cursor.fetchone()[0]
    
    cursor.execute('SELECT method, COUNT(*) FROM http_requests GROUP BY method')
    methods = cursor.fetchall()
    
    cursor.execute('SELECT status_code, COUNT(*) FROM http_requests WHERE status_code IS NOT NULL GROUP BY status_code')
    status_codes = cursor.fetchall()
    
    cursor.execute('SELECT AVG(duration_ms) FROM http_requests WHERE duration_ms > 0')
    avg_duration = cursor.fetchone()[0]
    
    cursor.execute('SELECT SUM(request_size + response_size) FROM http_requests')
    total_bytes = cursor.fetchone()[0] or 0
    
    print(f"\n{'='*100}")
    print("Statistics")
    print(f"{'='*100}\n")
    print(f"Total Requests: {total}")
    print(f"Unique URLs: {unique_urls}")
    print(f"Average Duration: {avg_duration:.2f} ms" if avg_duration else "Average Duration: N/A")
    print(f"Total Data Transferred: {total_bytes / 1024 / 1024:.2f} MB")
    
    print(f"\nRequests by Method:")
    for method, count in methods:
        print(f"  {method}: {count}")
    
    print(f"\nRequests by Status Code:")
    for status, count in status_codes:
        print(f"  {status}: {count}")
    
    print(f"\n{'='*100}\n")
    
    conn.close()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "list":
            limit = int(sys.argv[2]) if len(sys.argv) > 2 else 50
            view_all_requests(limit=limit)
        elif command == "view":
            request_id = int(sys.argv[2]) if len(sys.argv) > 2 else None
            view_request_details(request_id=request_id)
        elif command == "stats":
            get_statistics()
        else:
            print("Usage:")
            print("  python view_data.py list [limit]  - List all requests")
            print("  python view_data.py view [id]     - View request details")
            print("  python view_data.py stats         - Show statistics")
    else:
        view_all_requests()

