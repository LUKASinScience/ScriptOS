# Security

ScriptOS is a local desktop app and CLI: it runs scripts you choose with your own user account. It is meant for one person on a computer they do not share.

## Reporting a vulnerability

Please report problems privately, not in a public issue: on GitHub open the **Security** tab of this repository and choose **Report a vulnerability** (GitHub Security Advisories). Include the version, what you did, and what happened. This is a small project maintained by one person, so please allow a few days.

## What to expect from ScriptOS

- The secrets wallet encrypts values at rest, but the key sits next to the data. It protects against casual reading, not against someone with access to your account or backups. Details: [Security notes](docs/security.md).
- The risk scan is a heads-up for Python scripts, not a sandbox. Only run scripts from sources you trust.
- Resource limits are a safety net, not isolation.
- Only the latest release gets fixes.
