# HTTP Web Access Solution Dashboard

A framework-free, interactive teaching dashboard for the Computer Networks assignment **HTTP - Designing a Web Access Solution**.

## Project overview

This single-page demo explains and visualizes the complete solution for an internal application at `intranet.local`:

- Internal-only network access via private DNS, firewall controls, VPN/LAN access, and server access controls.
- HTTP/1.1 on the default port 80.
- Static files cached with `Cache-Control: public, max-age=86400`.
- Dynamic responses protected with `Cache-Control: no-store`.
- `Server: IntraWeb/1.0` on every response.
- Persistent connections to reduce repeated TCP connection setup overhead.

## Requirements

The dashboard uses only HTML5, CSS3, and vanilla JavaScript. It has no framework, backend, build step, external API, or external dependency.

## How to run in VS Code

To run the dashboard:

1. Open the `http-dashboard` folder in VS Code.
2. Open `index.html`.
3. Right-click `index.html`.
4. Select **Open with Live Server**.
5. The dashboard should open directly at:
	`http://127.0.0.1:5500/index.html`

Do not use **Go Live** while the parent `f:\web` folder is the active VS Code workspace, because Live Server will then show a directory listing for both projects. The intended workspace root is `http-dashboard` itself. You can also double-click `index.html` or use **Open with Default Browser**.

Select **Start HTTP Simulation** and use the other controls to demonstrate caching, headers, and dynamic content.

A local web server is optional. The page is designed to function immediately as a local file.

## How the HTTP simulation works

The simulator moves through DNS resolution, TCP connection establishment, the document request, the HTML response, and the dependent CSS, JavaScript, and image requests. The animated packet lane and live traffic panel are teaching visualizations; they do not generate real network traffic.

The resource requests remain separate HTTP requests. HTTP keep-alive means they reuse one persistent TCP connection, reducing connection-establishment overhead. It does not make every request/response exchange have zero round trips.

## Explanation of headers

Static resources use:

```text
Cache-Control: public, max-age=86400
Server: IntraWeb/1.0
Connection: keep-alive
```

`86400` seconds is 24 hours. Dynamic API responses use `Cache-Control: no-store`, so the browser must contact the server for fresh generated data. The Header Inspector shows the full response policy for HTML, CSS, JavaScript, images, and the Dynamic API.

## Explanation of caching

The Browser Cache Simulator models a first visit that fills the cache and a second visit where static resources become cache hits. The HTML, CSS, JavaScript, and image remain valid for 24 hours. Dynamic API data is not stored.

## Explanation of persistent connections

HTTP/1.1 persistent connections allow the browser to request multiple resources over one TCP connection. The dashboard counter shows one connection establishment and four resource requests to make the distinction clear: connection setup overhead is reduced, but separate resource requests still have network exchanges.

## HTTPS upgrade explanation

HTTPS changes the listener from port 80 to port 443 and adds TLS encryption. The upgrade requires a TLS certificate, an HTTPS listener, TLS configuration, a trusted internal CA or certificate, and an internal firewall rule for TCP 443. If HTTP remains enabled, it can redirect to HTTPS.

The internal-only access restriction, `Server: IntraWeb/1.0`, static 24-hour caching, and dynamic `no-store` policy are preserved after the upgrade.
