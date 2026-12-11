# Digital Wallet — المحفظة الرقمية

A single-page, interactive prototype for selective disclosure of identity documents and the reuse of refunded government-service credits. The project originated from a team idea selected for further evaluation in an Absher hackathon associated with Tuwaiq Academy, according to the developer. The team did not advance through the final selection. This version is a later development, not an official government application or an endorsed product.

## Problem and solution

Hotels, clinics, rental companies and other organisations sometimes request a full copy of an identity document even when only a limited set of information is needed. The prototype explores how a person can share only the attributes required for a specific purpose, reducing unnecessary exposure of personal information.

## Two interfaces, one page

- **Holder:** displays fictional national ID, driving licence, passport, and refunded service-credit balance. The holder chooses a recipient, reviews the disclosure scope, and approves generation of a signed temporary QR code.
- **Requester:** represents the receiving organisation. The signed token is transferred to the requester panel for this demonstration; the requester must verify it before the permitted claims appear. A token copied from another scope is rejected. Both panels share a browser in this prototype; they are not isolated production applications.

### Illustrative access policies

| Recipient | Allowed attributes in this prototype |
|---|---|
| Hotel | Name, ID number, ID expiry |
| Hospital | Name, date of birth, ID number |
| Car rental | Name, ID number, driving licence number, type and expiry |
| Traffic department | All implemented national ID and driving licence fields |
| Civil affairs | All implemented national ID fields |
| Passport department — domestic | All implemented national ID fields |
| Passport department — international | All implemented passport fields |
| Telecom provider | Name, ID number, ID expiry |
| Age verification | Over-18 result only |

These are hypothetical disclosure policies, not official legal requirements or permission grants. In production, policies would need to be defined by authorised parties and applicable data protection rules. The example IDs and personal data are fictional.

## Offline operation

1. During the first online session, the browser generates an ECDSA P-256 key pair using Web Crypto. The private device key is stored as a non-exportable CryptoKey in IndexedDB.
2. A local Python issuer signs separate audience-specific credentials valid for 24 hours. The browser stores them and the issuer public key locally. A service worker caches the interface and bundled dependencies.
3. When offline, the holder can create a fresh, device-signed presentation for the selected recipient, valid for up to 60 seconds and containing a random nonce. No server call is needed to create or verify that token after initial provisioning. The requester panel checks both signatures, audience, exact claim set, and validity times using the cached public key.
4. When connectivity returns, the app requests refreshed credentials; if a share is active, it creates a fresh token. Reloading offline requires the service worker to have finished caching first. Use localhost or HTTPS for Web Crypto and service workers.

A QR token is signed, not encrypted: anyone who obtains it can read its embedded claims. Audience matching does not authenticate a real recipient. The prototype does not implement global replay prevention, revocation checks while offline, authoritative identity issuance, real user authentication, or a secure multi-device production trust model. Those would be required before real identity data could be handled.

## Government-service credits (simulation)

The proposed wallet consolidates refunded government-service balances into one place, allowing them to be reused for service fees such as fines, ID renewal and driving licence renewal. The demo uses a SQLite ledger and fictional balances and amounts. Payments require a connection to the local backend. Request IDs prevent duplicate processing of a retried request; no real money moves and no government platform is integrated.

## Technologies

Python, Django, React, SQLite, Web Crypto API, ECDSA P-256, IndexedDB, Service Worker, QR Code.

## Run locally (Windows)

Open CMD inside the directory containing `manage.py`:

```cmd
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py runserver
```

Open <http://127.0.0.1:8000/>. The frontend is bundled; Node.js is not needed to run the project. No migrations or account creation are needed. If Django is unavailable, `python run_demo.py` starts a local demonstration server with the same Python services (requires `cryptography`). Do not expose either server publicly.

## Demonstration

1. Choose a hotel in the holder panel, approve sharing, then click Verify in the requester panel.
2. Compare the result with Traffic or international Passport access. Each scope discloses different fields.
3. After loading credentials and waiting for the service worker, enable offline mode in browser developer tools, generate a token and verify it. Re-enable connectivity to refresh credentials.
4. Choose a service and simulate a payment. View the transaction history.

## Screenshots

## Screenshots

### Digital Wallet Overview
![Overview](screenshots/overview.png)

### Hotel - Limited Identity Disclosure
![Hotel](screenshots/hotel.png)

### Traffic Department - ID and Driving Licence
![Traffic](screenshots/traffic.png)

### Passport Verification
![Passport](screenshots/passport.png)

### Offline Token Generation
![Offline](screenshots/offline.png)

### Government Service Payment Simulation
![Payment](screenshots/payment.png)


## Privacy and attribution

Do not publish `local_data/`, private signing keys, databases, environment files, real identity records, or generated tokens. The event and academy names provide historical context only; there is no official affiliation or endorsement. Official logos are not bundled. The frontend includes React/ReactDOM/Scheduler and qrcode.react under their respective licenses (see `web/licenses/`).

Developer: Abdullah Khaled Alawadh — https://github.com/abdullah-140
