# HTTP Finder - HTTP Request Capture Proxy

A Python application that acts as an HTTP proxy to capture and log all HTTP requests made through a browser. All captured data is stored in a SQLite database for analysis.

## Features

Captures the following data for each HTTP request:
- **Status Code**: HTTP response status code
- **Method**: HTTP method (GET, POST, PUT, DELETE, etc.)
- **URL**: Full request URL
- **Media Type**: Content-Type header
- **Headers**: All HTTP headers
- **Cookies**: Parsed cookies from requests
- **Request Body**: Request payload
- **Response Body**: Response content
- **Timing**: Request duration in milliseconds

## Installation

1. Install Python 3.7 or higher

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Starting the Proxy Server

Run the proxy server:
```bash
python proxy_server.py [port] [database_path]
```

Default values:
- Port: `8080`
- Database: `http_capture.db`

Example:
```bash
python proxy_server.py 8080 http_capture.db
```

### Configuring Your Browser

#### Chrome/Edge:
1. Open Settings → Advanced → System
2. Click "Open your computer's proxy settings"
3. Or use command line:
   ```bash
   chrome.exe --proxy-server="http://127.0.0.1:8080"
   ```

#### Firefox:
1. Open Settings → General → Network Settings
2. Select "Manual proxy configuration"
3. Set HTTP Proxy: `127.0.0.1` Port: `8080`
4. Check "Use this proxy server for all protocols"

#### Using Environment Variables:
```bash
# Windows PowerShell
$env:HTTP_PROXY="http://127.0.0.1:8080"
$env:HTTPS_PROXY="http://127.0.0.1:8080"

# Linux/Mac
export HTTP_PROXY=http://127.0.0.1:8080
export HTTPS_PROXY=http://127.0.0.1:8080
```

**Important**: For HTTPS traffic, you'll need to install the mitmproxy certificate:
1. After starting the proxy, visit: http://mitm.it
2. Download and install the certificate for your platform
3. Follow the platform-specific installation instructions

### Viewing Captured Data

Use the `view_data.py` script to view captured requests:

```bash
# List all requests (last 50 by default)
python view_data.py list

# List last N requests
python view_data.py list 100

# View details of a specific request
python view_data.py view [request_id]

# View the most recent request
python view_data.py view

# Show statistics
python view_data.py stats
```

## Database Schema

The SQLite database contains a single table `http_requests` with the following columns:

- `id`: Primary key (auto-increment)
- `timestamp`: Request timestamp (ISO format)
- `method`: HTTP method
- `url`: Full request URL
- `status_code`: HTTP status code
- `media_type`: Content-Type header
- `headers`: JSON string of all headers
- `cookies`: JSON string of parsed cookies
- `request_body`: Request body content
- `response_body`: Response body content
- `request_size`: Size of request in bytes
- `response_size`: Size of response in bytes
- `duration_ms`: Request duration in milliseconds
- `created_at`: Database insertion timestamp

## Example

1. Start the proxy:
   ```bash
   python proxy_server.py
   ```

2. Configure your browser to use the proxy (127.0.0.1:8080)

3. Browse the web normally - all requests will be captured

4. View captured data:
   ```bash
   python view_data.py list
   python view_data.py stats
   ```

## Notes

- The proxy captures both HTTP and HTTPS traffic
- For HTTPS, you must install the mitmproxy CA certificate
- Large request/response bodies may be truncated in the view script for readability
- Binary data is stored as text representation with size information
- The proxy runs on localhost by default for security

## Troubleshooting

**Certificate errors for HTTPS:**
- Visit http://mitm.it when the proxy is running
- Download and install the certificate for your operating system
- Restart your browser after installing the certificate

**Connection refused:**
- Make sure the proxy is running on the specified port
- Check if another application is using the same port
- Verify firewall settings

**No requests captured:**
- Verify browser proxy settings are correct
- Check that the proxy server is running
- For HTTPS, ensure the certificate is installed

## License
BSD 3-Clause License

Copyright (c) 2025, Robbi Nespu

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are met:

1. Redistributions of source code must retain the above copyright notice, this
   list of conditions and the following disclaimer.

2. Redistributions in binary form must reproduce the above copyright notice,
   this list of conditions and the following disclaimer in the documentation
   and/or other materials provided with the distribution.

3. Neither the name of the copyright holder nor the names of its
   contributors may be used to endorse or promote products derived from
   this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE
FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,
OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

