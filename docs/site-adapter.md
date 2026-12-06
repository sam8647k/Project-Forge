# Site adapter setup

The browser adapter does not assume that the target UI has stable selectors. Configure these values after inspecting the authorized site:

- `FORGE_TARGET_URL`: chat URL.
- `FORGE_SITE_INPUT_SELECTOR`: prompt input.
- `FORGE_SITE_SEND_SELECTOR`: send control.
- `FORGE_SITE_RESPONSE_SELECTOR`: assistant response container.
- `FORGE_SITE_NEW_CHAT_SELECTOR`: optional new-chat control.

Prefer stable accessible roles and labels when possible. The persistent profile stores login state locally; protect it as a credential. Never commit cookies or the browser profile.

Validate response completion, streaming behavior, selector uniqueness, login expiration, quota messages, and stop behavior before live use. This adapter does not bypass CAPTCHAs, service controls, access restrictions, quotas, or rate limits.
