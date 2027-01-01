# 2. Slint with the Material style for desktop and mobile

Date: 2027-01-01 · Status: superseded by [ADR 0006](0006-egui-for-native-clients.md)

## Context
The native clients must be Rust, use Material Design, and run on Windows, macOS, Linux, Android and
iOS with one UI codebase, without a WebView.

## Decision
Use [Slint](https://slint.dev) with its built-in `material` style.

## Consequences
- **Licensing:** Slint is GPL-3.0 / Royalty-free / commercial. We use it under the **Royalty-free
  licence for desktop, mobile and web applications**. This keeps our own code MIT, but the apps
  must show Slint attribution (the `AboutSlint` widget), and the licence doesn't cover embedded
  devices. `cargo deny` allows `LicenseRef-Slint-Royalty-free-2.0`.
- **Risks to check in the spike before M6:** background audio on Android and iOS, and whether EPUB
  rendering is good enough in Slint. The fallback is a system WebView only for the reader view.
- Alternatives considered: Dioxus/Tauri (WebView-based, which the requirements rule out), egui (not
  Material, and weak on mobile), Flutter with a Rust core (Dart UI, not Rust).
