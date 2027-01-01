# 4. GitHub Sponsors licence keys: signed per email, 128-bit feature mask

Date: 2027-01-01 · Status: accepted (replaces the JSON entitlement token sketched in the first plan)

## Context
Supporters pay through GitHub Sponsors. Some nice-to-have client features are unlocked for them.
The code is MIT, so this only needs to be a fair nudge, with no licence server and no phoning home.

## Decision
- Key = Ed25519 signature over `"echobook-license-v1\0" ‖ normalised email ‖ "\0" ‖ mask (u128 LE) ‖
  expires (u32 LE, days since 1970, 0 = never)`. The text form is `EB1-` + base32 of
  `version ‖ mask ‖ expires ‖ signature` (85 bytes, 136 characters, grouped in eights).
- **The email isn't stored in the key.** The client checks it with the signed-in account's email.
  A key therefore works only for that account, stays short, and doesn't carry personal data.
- **Mask:** bit *n* turns on `Feature` *n*. Bit numbers are permanent (a test enforces it). Unknown
  bits are ignored, so `--all` (every bit) also covers features added later.
- The public key is built into the clients (`echobook-core::license::PUBLIC_KEY`). The secret key
  lives only with the maintainer, used by `tools/echobook-license`.
- The server stores the pasted key on the user's account without checking it. Each client fetches
  it and checks it locally, with `Entitlements::guard` as the only gate.
- Default validity is about 13 months for recurring sponsors (`--days 400`). `--never` is for
  one-time or lifetime supporters.

## Consequences
- No revocation: a key is valid until it expires. Keep expiry dates reasonable.
- The key is bound only to an email. Sharing a key means sharing an account email, which is
  friction enough.
- Losing the secret key means new keys need a client release with a new public key (old keys keep
  working if both keys are accepted during the transition). Back the key up.
- Issuing is manual at first (the Sponsors dashboard export gives emails of sponsors who share
  them). A Sponsors-webhook issuer can automate it later without changing the key format.
