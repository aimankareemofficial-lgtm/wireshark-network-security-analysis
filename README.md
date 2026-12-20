\# Wireshark Network Security Analysis: HTTP vs HTTPS



\*\*Introduction to Cybersecurity: Semester Project\*\*

\*\*Presented by:\*\* Aiman Kareem



> If your data travels over HTTP, it is a postcard anyone can read.

> Over HTTPS, it is a sealed envelope.



\---



\## 1. Overview



This project uses \*\*Wireshark\*\* to compare what a network observer can see when a web

application uses plain \*\*HTTP\*\* versus \*\*HTTPS (HTTP over TLS)\*\*. It also shows, in a

controlled local lab, how a \*\*man-in-the-middle (MITM) proxy\*\* can read and modify HTTP

traffic, and how an exposed \*\*session cookie\*\* can be replayed to impersonate a user

(\*\*session hijacking\*\*).



\*\*Research question:\*\* What changes in Wireshark when the same kind of web interaction

uses HTTP instead of HTTPS?



\## 2. Objectives



1\. Capture traffic and filter relevant conversations in Wireshark.

2\. Identify readable request data (form fields, cookies) in HTTP.

3\. Recognize the TLS handshake and encrypted application-data records in HTTPS.

4\. Understand how an exposed session identifier enables session abuse.

5\. Recommend defenses: HTTPS, secure cookie settings and safe session handling.



\## 3. Key Findings



| Scenario | What a network observer sees |

|---|---|

| \*\*HTTP\*\* | Form fields (username, password) and cookies in readable text |

| \*\*HTTPS / TLS\*\* | Handshake, then encrypted "Application Data" only |

| \*\*MITM over HTTP\*\* | The proxy can read \*\*and modify\*\* responses (tampering) |

| \*\*Session hijacking\*\* | A copied session ID is accepted by the server without the password |



\*\*Tampering\*\* means modifying data in transit. HTTP offers no encryption and no integrity

protection, so an attacker in the middle can both read and change the traffic.



\## 4. Lab Architecture



```

Browser --> MITM proxy (127.0.0.1:9000) --> Local server (127.0.0.1:8081)

&#x20;                         |

&#x20;              Wireshark (loopback capture)

```



| File | Role |

|---|---|

| `server.py` | Local demo web server on port 8081. Serves a login page, `/dashboard` (requires a valid session) and `/logout`. Issues an `SID` cookie with `HttpOnly` and `SameSite=Lax`. |

| `proxy.py` | Loopback MITM demo proxy on port 9000. Forwards requests to the server, logs the dummy login form and session ID, and injects a red "DEMO NOTICE" into the dashboard HTML to demonstrate tampering. |

| `requirements.txt` | Dependency note. The scripts use only the Python standard library. |



The server intentionally omits the `Secure` cookie flag because the lab runs over plain HTTP.



\## 5. How to Run the Live Demo



\*\*Requirements:\*\* Python 3 and Wireshark (with Npcap on Windows).



1\. Open two terminals (Command Prompt) in this folder.

2\. Terminal 1: `python server.py`

3\. Terminal 2: `python proxy.py`

4\. Start a Wireshark capture on the \*\*loopback adapter\*\* (on Windows: "Adapter for loopback traffic capture").

&#x20;  Display filter: `tcp.port == 9000 || tcp.port == 8081`

5\. In a browser open \*\*http://127.0.0.1:9000\*\* (the proxy, not port 8081) and log in with the

&#x20;  pre-filled dummy credentials.

6\. Observe the proxy terminal: it prints the login form body and the session ID.

&#x20;  The dashboard shows a red notice that the \*\*proxy\*\* injected.

7\. In Wireshark, stop the capture, filter `http`, select `POST /login`, then

&#x20;  \*\*Follow -> TCP Stream\*\* to see the readable request and the `Set-Cookie` header.

8\. \*\*Session replay\*\* (copy the SID printed by the proxy):

&#x20;  ```

&#x20;  curl -i http://127.0.0.1:9000/dashboard

&#x20;  curl -i -H "Cookie: SID=<paste-sid-here>" http://127.0.0.1:9000/dashboard

&#x20;  ```

&#x20;  The first request returns `401 Unauthorized`; the second returns `200 OK` as the logged-in user.

9\. Compare with an HTTPS capture: filter `tls` or `tls.app\_data` and note that only encrypted

&#x20;  records are visible.



\## 6. Packet Captures (`pcaps/`)



| File | Content |

|---|---|

| `local\_login.pcapng` | Plain HTTP login to a local server; credentials visible |

| `MITM\_PROXY.pcapng` | Browser -> proxy (9000) -> server traffic |

| `Session\_hijack.pcapng` | Login, session cookie, and `/dashboard` access (`200` with a valid cookie, `401` without) |

| `testphp.vulnweb.com.pcapng` | HTTP login to a deliberately vulnerable practice website |



\*\*Useful Wireshark display filters:\*\*

`http` · `tls` · `tls.app\_data` · `http.request.method == "POST"` · `tcp.port == 9000`



> \*\*Note:\*\* the earlier captures were recorded with a previous version of the local server

> (port 8080, cookie name `session\_id`). The final scripts in this repository use

> port 8081 and the cookie name `SID`. The concepts demonstrated are identical.



\## 7. Recommended Defenses



\- \*\*Use HTTPS everywhere\*\* and configure TLS correctly; never send sensitive data over HTTP.

\- \*\*Protect cookies:\*\* set `Secure`, `HttpOnly` and an appropriate `SameSite` attribute.

&#x20; Note that `HttpOnly` stops scripts from reading a cookie, but it does not stop network

&#x20; sniffing; HTTPS and the `Secure` flag are needed for that.

\- \*\*Manage sessions safely:\*\* use unpredictable tokens, rotate them after login, expire

&#x20; them, and invalidate them on logout.

\- \*\*Validate certificates:\*\* do not bypass browser certificate warnings.

\- \*\*Test ethically:\*\* use dummy credentials and only systems you own or have permission to test.



\## 8. Limitations



\- The lab runs only on `127.0.0.1` and is deliberately simplified.

\- Saved captures show recorded traffic, not necessarily a live reproducible system.

\- Results depend on the exact traffic captured, the selected interface and the display filter.

\- HTTPS content cannot be read without the necessary keys; this project does not attempt to break TLS.



\## 9. Ethics and Scope



Everything runs locally on `127.0.0.1` with \*\*dummy credentials\*\*. This project is for

\*\*education only\*\*. Do not capture traffic on, or test, networks or systems you do not own

or do not have explicit permission to test.



\## 10. Repository Contents



```

wireshark-network-security-analysis/

├── README.md

├── requirements.txt

├── server.py

├── proxy.py

├── pcaps/          packet captures

├── screenshots/    demo screenshots

├── slides/         final\_cyber\_project.pptx

└── report/         project report

```

