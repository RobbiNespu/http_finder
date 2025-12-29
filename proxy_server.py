#!/usr/bin/env python3
"""
HTTP Proxy Server that captures all HTTP requests and saves them to SQLite.
"""

import sqlite3
import json
import time
import asyncio
from datetime import datetime
from typing import Optional
from mitmproxy import http, options
from mitmproxy.tools.dump import DumpMaster
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class HTTPCaptureProxy:
    def __init__(self, db_path: str = "http_capture.db"):
        """Initialize the proxy with database connection."""
        self.db_path = db_path
        self.init_database()
        logger.info(f"Proxy initialized with database: {db_path}")
    
    def init_database(self):
        """Create SQLite database and tables if they don't exist."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS http_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                method TEXT NOT NULL,
                url TEXT NOT NULL,
                status_code INTEGER,
                media_type TEXT,
                headers TEXT,
                cookies TEXT,
                request_body TEXT,
                response_body TEXT,
                request_size INTEGER,
                response_size INTEGER,
                duration_ms REAL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
        logger.info("Database initialized successfully")
    
    def save_request(self, flow: http.HTTPFlow):
        """Save captured HTTP request/response to database."""
        try:
            start_time = getattr(flow, 'start_time', time.time())
            end_time = getattr(flow, 'end_time', time.time())
            duration_ms = (end_time - start_time) * 1000 if hasattr(flow, 'end_time') else 0
            
            # Extract request data
            request = flow.request
            method = request.method
            url = str(request.pretty_url)
            
            # Get media type from Content-Type header
            media_type = request.headers.get("Content-Type", "")
            if not media_type and flow.response:
                media_type = flow.response.headers.get("Content-Type", "")
            
            # Extract headers
            headers = dict(request.headers)
            
            # Extract cookies
            cookies = {}
            if "Cookie" in request.headers:
                cookie_header = request.headers["Cookie"]
                for cookie in cookie_header.split(";"):
                    if "=" in cookie:
                        key, value = cookie.split("=", 1)
                        cookies[key.strip()] = value.strip()
            
            # Request body
            request_body = ""
            if request.content:
                try:
                    # Try to decode as text
                    request_body = request.content.decode('utf-8', errors='replace')
                except:
                    request_body = f"<binary data: {len(request.content)} bytes>"
            
            # Response data
            status_code = None
            response_body = ""
            response_size = 0
            
            if flow.response:
                response = flow.response
                status_code = response.status_code
                if response.content:
                    response_size = len(response.content)
                    try:
                        response_body = response.content.decode('utf-8', errors='replace')
                    except:
                        response_body = f"<binary data: {len(response.content)} bytes>"
            
            # Save to database
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO http_requests 
                (timestamp, method, url, status_code, media_type, headers, cookies, 
                 request_body, response_body, request_size, response_size, duration_ms)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                datetime.now().isoformat(),
                method,
                url,
                status_code,
                media_type,
                json.dumps(headers),
                json.dumps(cookies),
                request_body,
                response_body,
                len(request.content) if request.content else 0,
                response_size,
                duration_ms
            ))
            
            conn.commit()
            conn.close()
            
            logger.info(f"Captured: {method} {url} - Status: {status_code}")
            
        except Exception as e:
            logger.error(f"Error saving request to database: {e}", exc_info=True)
    
    def request(self, flow: http.HTTPFlow):
        """Called when a client request has been received."""
        flow.start_time = time.time()
        logger.debug(f"Request: {flow.request.method} {flow.request.pretty_url}")
    
    def response(self, flow: http.HTTPFlow):
        """Called when a server response has been received."""
        flow.end_time = time.time()
        self.save_request(flow)
    
    def error(self, flow: http.HTTPFlow):
        """Called when a flow error has occurred."""
        flow.end_time = time.time()
        logger.error(f"Error in flow: {flow.error}")
        # Still save the request even if there was an error
        try:
            self.save_request(flow)
        except:
            pass


async def run_proxy_async(port: int, db_path: str):
    """Async function to run the proxy server."""
    proxy = HTTPCaptureProxy(db_path)
    
    # Configure mitmproxy options
    opts = options.Options(listen_port=port)
    
    logger.info(f"Starting HTTP proxy on port {port}")
    logger.info(f"Configure your browser to use HTTP proxy: 127.0.0.1:{port}")
    logger.info(f"Captured data will be saved to: {db_path}")
    
    # Create the proxy master inside async context (so get_running_loop() works)
    master = DumpMaster(opts)
    master.addons.add(proxy)
    
    # Run the proxy
    await master.run()


def run_proxy(port: int = 8080, db_path: str = "http_capture.db"):
    """Run the proxy server."""
    try:
        asyncio.run(run_proxy_async(port, db_path))
    except KeyboardInterrupt:
        logger.info("Proxy server stopped by user")
    except Exception as e:
        logger.error(f"Error running proxy: {e}", exc_info=True)


if __name__ == "__main__":
    import sys
    
    port = 8080
    db_path = "http_capture.db"
    
    if len(sys.argv) > 1:
        port = int(sys.argv[1])
    if len(sys.argv) > 2:
        db_path = sys.argv[2]
    
    run_proxy(port, db_path)

