# IntraWeb/1.0

## 1. Project Objective

IntraWeb/1.0 is a small internal dashboard for the **HTTP - Designing a Web Access Solution** Computer Networks assignment. It demonstrates browser caching, dynamic versus static responses, HTTP headers, persistent connections, and controlled LAN access using Python 3 and Flask. All employee and network values are dummy demonstration data.

## 2. Assignment Requirements

- HTTP service on port 80, with no HTTPS in this demonstration.
- Static dashboard HTML, CSS, JavaScript, and PNG image cached for exactly 24 hours.
- Dynamic JSON data is never cached.
- Every response identifies the service as `IntraWeb/1.0`.
- The service listens on all local interfaces for a private-LAN demonstration. Windows Firewall must restrict port 80 to the Private network profile or the approved local subnet; do not port-forward it to the internet.

## 3. How the Application Works

`/dashboard` renders the dashboard document. Flask serves CSS, JavaScript, and the image from `static/`. The browser downloads those resources once and may reuse them for 86,400 seconds. The deferred JavaScript makes one `GET /api/dashboard-data` request, updates the statistic cards, and maintains the local clock without reloading any static resource.

The application uses the Flask development server for a classroom/local demonstration. Flask is not configured for HTTP/2 here. `Connection: keep-alive` demonstrates persistent HTTP/1.1 connections where the client and server support them; browser caching is the main round-trip reduction.

## 4. Install Python Dependencies

Open PowerShell in this `IntraWeb` directory:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, or use `.venv\Scripts\python.exe` directly.

## 5. Run the Application

Port 80 normally requires an Administrator PowerShell on Windows. Start VS Code or PowerShell as Administrator, activate the environment, then run:

```powershell
python app.py
```

The server binds to `0.0.0.0:80`, making it reachable through the computer's network interfaces. Visit `http://localhost/dashboard` on the server. Stop it with `Ctrl+C`.

## 6. Configure `intranet.local`

Find the actual LAN address first:

```powershell
ipconfig
```

In the adapter currently connected to the company/private network, copy the **IPv4 Address** (for example, your real address will look like `192.168.x.x` or `10.x.x.x`; do not copy an example). Open Notepad as Administrator and open:

`C:\Windows\System32\drivers\etc\hosts`

Add one line using your actual IPv4 address:

```text
YOUR_ACTUAL_LAN_IPV4 intranet.local
```

For example, if `ipconfig` reports `192.168.1.42`, the line is `192.168.1.42 intranet.local`. Save the file. Flush the local DNS cache with `ipconfig /flushdns`, then open `http://intranet.local/dashboard`.

For another LAN computer to use the name, add the same `ACTUAL_SERVER_LAN_IPV4 intranet.local` line to that computer's hosts file, or configure an internal DNS record instead. Hosts-file entries are local to each computer.

## 7. LAN Access and Firewall

On the server, identify the active network as **Private** in Windows Settings. Create an inbound TCP rule for local port 80 limited to the Private profile and, where appropriate, the local subnet. Do not enable the rule for Public networks, do not bind a router port-forward, and do not expose the machine's port 80 to the public internet. A typical Administrator PowerShell command is:

```powershell
New-NetFirewallRule -DisplayName "IntraWeb HTTP (Private LAN)" -Direction Inbound -Protocol TCP -LocalPort 80 -Action Allow -Profile Private
```

For a stricter environment, use Windows Firewall advanced settings to set **Remote IP addresses** to the organization's actual private subnet. Coordinate with the network administrator before changing a managed firewall.

## 8. Cache and Header Behavior

Static responses from `/dashboard` and `/static/*` contain:

```text
Cache-Control: public, max-age=86400
Server: IntraWeb/1.0
```

`max-age=86400` is exactly 24 hours. The API response contains:

```text
Cache-Control: no-store
Server: IntraWeb/1.0
```

The `after_request` hook sets the application header on every response. The custom Werkzeug request handler also changes the development server's own version string so it does not add `Werkzeug/...`. Error responses are JSON and use `no-store`. The `Connection: keep-alive` header asks for persistent HTTP/1.1 connections where supported.

## 9. Browser Developer Tools Test

1. Open Chrome or Edge at `http://intranet.local/dashboard`.
2. Press **F12**, choose **Network**, and reload the page.
3. Select the CSS, JS, or `dashboard.png` request. Check **Request URL**, **Status Code**, **Response Headers**, **Size**, and **Timing**. Confirm `Cache-Control: public, max-age=86400` and `Server: IntraWeb/1.0`.
4. Select `api/dashboard-data`. Confirm `Cache-Control: no-store` and `Server: IntraWeb/1.0`.
5. Reload again and inspect the resource size/status. A cached static resource may show `(memory cache)` or `(disk cache)` depending on browser behavior, while the dynamic API is requested again because it cannot be stored.

## 10. First-Time Page-Load Request/Response Sequence

1. The browser requests `GET /dashboard`; Flask returns the HTML with the static cache policy.
2. The browser parses the HTML and requests the linked CSS, deferred JS, and PNG. Each gets the 24-hour policy. These independent resources can be fetched efficiently over persistent connections.
3. After the document is ready, the one JavaScript `fetch` requests `GET /api/dashboard-data`. Flask generates the current server time and request count and returns JSON with `no-store`.
4. JavaScript updates the cards. The local clock updates in the browser, so it does not create repeated API round trips.

## 11. Changes Required for HTTPS Later

- Obtain a TLS certificate for `intranet.local` from an internal certificate authority or use a certificate trusted by all clients.
- Add an HTTPS listener on port 443, ideally behind a production WSGI server or reverse proxy.
- Adjust the internal firewall for TCP 443 and remove or restrict port 80 as appropriate.
- If HTTP is retained, redirect HTTP to HTTPS.
- Keep `Cache-Control: public, max-age=86400` for static resources and `Cache-Control: no-store` for dynamic data.
- Keep `Server: IntraWeb/1.0` and maintain internal-only access.

## How This Implementation Satisfies the Assignment

| Requirement | Implementation | How to Verify |
|---|---|---|
| Static content cached 24 hours | `/dashboard` and `/static/*` use `public, max-age=86400` | Network response headers for HTML, CSS, JS, and PNG |
| Dynamic content not cached | `/api/dashboard-data` uses `no-store` and generated JSON | API response headers and repeated reload |
| HTTP port 80 | `app.run(..., port=80)` | URL and server startup output |
| Exact server identity | Flask `after_request` plus custom request handler set `IntraWeb/1.0` | Network response `Server` header |
| Internal/LAN-only access and fewer round trips | LAN binding, scoped firewall guidance, static caching, one API fetch, and keep-alive | Test from same LAN, inspect Network waterfall and firewall scope |

## Project Structure

```text
IntraWeb/
├── app.py
├── requirements.txt
├── README.md
├── templates/
│   └── dashboard.html
└── static/
    ├── css/style.css
    ├── js/script.js
    └── images/dashboard.png
```
