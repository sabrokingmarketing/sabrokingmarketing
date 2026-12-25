# Security

Found a problem? Email kelvin@sabroking.co.za. Please do not open a public issue.

What protects this site:

- No database, no login, no admin panel, no plugins and no outside scripts.
- A strict Content Security Policy: only files from this site can run or load, inline scripts and styles are blocked, and Trusted Types is enforced.
- The site cannot be placed inside another website (clickjacking protection).
- HTTPS only (HSTS), no content sniffing, a private referrer, and camera, microphone, location and payment access switched off.
- `tools/check.py` runs on every push and fails if any of this is weakened or a secret key is committed.

Never commit passwords, API keys, `.env` files or source design files to this repository.
