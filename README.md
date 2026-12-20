# Wireshark Network Security Analysis: HTTP vs HTTPS

**Introduction to Cybersecurity — Semester Project**  
**Author:** Aiman Kareem

> *"If your data travels over HTTP, it is a postcard anyone can read. Over HTTPS, it is a sealed envelope."*

---

## Overview

This project uses **Wireshark** to compare what a network observer can see when a web application uses plain **HTTP** versus **HTTPS (HTTP over TLS)**. In a controlled local lab using dummy credentials, it demonstrates:

1. Plaintext exposure of form data and cookies over HTTP.
2. Active response modification (**tampering**) using a man-in-the-middle (MITM) proxy.
3. Impersonation via an exposed session cookie (**session hijacking**).

**Research Question:** What changes in Wireshark when the same web interaction uses HTTP instead of HTTPS?

---

## Key Findings

| Scenario | What a Network Observer Sees |
| :--- | :--- |
| **HTTP** | Form fields (username, password) and cookies in readable plaintext |
| **HTTPS / TLS** | TLS handshake, followed by encrypted `Application Data` only |
| **MITM over HTTP** | Proxy can read **and modify** responses in transit (tampering) |
| **Session Hijacking** | A copied session ID is accepted by the server without the password |

Because HTTP lacks both encryption and integrity protection, an attacker positioned between client and server can both eavesdrop on and alter traffic.

---

## Lab Architecture

```text
Browser  --->  MITM Proxy (127.0.0.1:9000)  --->  Local Server (127.0.0.1:8081)
                           |
               Wireshark (loopback capture)
```

| File | Role |
| :--- | :--- |
| `server.py` | Local demo web server on port `8081`. Serves a login page, `/dashboard` (requires a valid session), and `/logout`. Issues a `SID` cookie with `HttpOnly` and `SameSite=Lax`. |
| `proxy.py` | Loopback MITM demo proxy on port `9000`. Forwards traffic to the server, logs the dummy login form and session ID, and injects a red `DEMO NOTICE` into the dashboard HTML to demonstrate tampering. |
| `requirements.txt` | Dependency note. All scripts use the Python standard library only. |

*Note: The server intentionally omits the `Secure` cookie flag because the local lab runs over plain HTTP.*

---

## How to Run the Live Demo

**Prerequisites:** Python 3 and Wireshark (with Npcap on Windows).

1. Open two terminal windows in the project root directory.
2. Start the local server in **Terminal 1**:
   ```bash
   python server.py
   ```
3. Start the MITM proxy in **Terminal 2**:
   ```bash
   python proxy.py
   ```
4. Open Wireshark and capture on the loopback interface (Windows: **Adapter for loopback traffic capture**) using the display filter:
   ```text
   tcp.port == 9000 || tcp.port == 8081
   ```
5. In your browser, visit **http://127.0.0.1:9000** (the proxy, not port `8081`) and sign in with the pre-filled dummy credentials.
6. Observe the proxy terminal logging the form body and session ID, and the injected red notice on the dashboard page.
7. Stop the Wireshark capture, filter for `http`, select `POST /login`, and choose **Follow → TCP Stream** to view the readable credentials and `Set-Cookie` header.
8. Test **session replay** using the `SID` printed by the proxy:
   ```bash
   # Without cookie -> returns 401 Unauthorized
   curl -i [http://127.0.0.1:9000/dashboard](http://127.0.0.1:9000/dashboard)

   # With stolen cookie -> returns 200 OK
   curl -i -H "Cookie: SID=<YOUR_SID>" [http://127.0.0.1:9000/dashboard](http://127.0.0.1:9000/dashboard)
   ```
9. Compare against an HTTPS capture using the filters `tls` or `tls.app_data` to confirm only encrypted records appear.

---

## Packet Captures (`pcaps/`)

| File | Description |
| :--- | :--- |
| `local_login.pcapng` | Plain HTTP login to a local server with credentials visible |
| `MITM_PROXY.pcapng` | Browser → proxy (`9000`) → server traffic |
| `Session_hijack.pcapng` | Login, session cookie capture, and `/dashboard` access (`200` with valid cookie, `401` without) |
| `testphp.vulnweb.com.pcapng` | HTTP login against a deliberately vulnerable practice site |

**Useful Wireshark Display Filters:**  
`http` · `tls` · `tls.app_data` · `http.request.method == "POST"` · `tcp.port == 9000`

*Note: Earlier captures were recorded against a prior version of the local server (port `8080`, cookie name `session_id`). The final scripts in this repository use port `8081` and cookie name `SID`; the demonstrated concepts are identical.*

---

## Recommended Defenses

- **Enforce HTTPS everywhere:** Configure TLS properly and avoid transmitting sensitive data over plain HTTP.
- **Harden cookies:** Apply `Secure`, `HttpOnly`, and appropriate `SameSite` flags. (`HttpOnly` blocks client-side script access, but does not prevent network sniffing—HTTPS and `Secure` are required for transit protection.)
- **Manage sessions safely:** Generate unpredictable tokens, rotate them upon login, enforce expiration, and invalidate them on logout.
- **Respect certificate validation:** Never bypass browser TLS certificate warnings.

---

## Limitations & Ethics

- **Scope:** Everything runs locally on `127.0.0.1` using **dummy credentials** for **educational purposes only**.
- **Limitations:** The lab is intentionally simplified. Saved captures reflect recorded traffic rather than a live production environment, and results depend on the capture interface and display filters. HTTPS payloads cannot be decrypted without the required keys; this project does not attempt to break TLS.
- **Ethical Use:** Only capture traffic on, or test, networks and systems you own or have explicit permission to assess.

---

## Repository Structure

```text
wireshark-network-security-analysis/
├── README.md
├── requirements.txt
├── server.py
├── proxy.py
├── pcaps/          # Wireshark packet captures (.pcapng)
├── screenshots/    # Demo and analysis screenshots
├── pptx/           # Project presentation slides (.pptx)
└── report/         # Written project report
```
