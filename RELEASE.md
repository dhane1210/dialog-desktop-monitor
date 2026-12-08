# v2.0.0 release notes

Dialog Desktop Monitor v2 packages the existing desktop widget for clean installation. It includes first-run instructions and a reproducible Windows build. Download the Windows x64 ZIP from this release and follow the README to connect your MyDialog account.

## Checks before publishing

- Build from the v2.0.0 source commit using the **Build desktop downloads** workflow. Test its Windows ZIP on a clean Windows desktop with Chrome, without a separate Python installation or an existing app profile.
- Verify first sign-in and OTP if prompted, allowance and balance against MyDialog, manual refresh, hourly refresh, session reuse after restart, and reconnect after sign-out or expiry.
- Inspect the source snapshot and archive for browser profiles, personal data, and unwanted build files. Record the tested Windows version in the release notes.
- Publish the verified ZIP and tag as v2.0.0. Build the Linux archive from the same tag, run the same checks on Ubuntu 24.04 Desktop x64, and add the archive to the existing release when it passes. Record the exact Ubuntu version tested and add Linux extraction and launch instructions to the README.
