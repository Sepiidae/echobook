# 6. egui/eframe for desktop and mobile

Date: 2027-01-01 · Status: accepted. Supersedes [ADR 0002](0002-slint-material-for-native-clients.md).

## Context
ADR 0002 chose Slint. Slint's licence choices are GPL-3.0, a paid commercial licence, or a
royalty-free licence that requires attribution in every app. The maintainer doesn't want the apps
to depend on a toolkit with paid licensing. The requirements are unchanged: Rust, one UI codebase
for Windows, macOS, Linux, Android and iOS, Material Design look, and no WebView.

## Decision
Use [egui](https://github.com/emilk/egui) with [eframe](https://crates.io/crates/eframe) (MIT OR
Apache-2.0). The screens live in `crates/echobook-ui`, shared by `apps/desktop` and `apps/mobile`.
egui has no Material widgets, so `echobook_ui::theme` provides a Material 3 light and dark scheme
(seed #6750A4), spacing and type scale, with a WCAG contrast test. The apps are thin eframe shells;
Android uses eframe's NativeActivity (`android_main`) as RustyAmp does.

## Consequences
- **Licensing:** all UI code is MIT/Apache-2.0. No attribution screen is required. `cargo deny` no
  longer allows the Slint licence; it allows OFL-1.1 and Ubuntu-font-1.0 for egui's bundled fonts.
- **Look:** Material is approximated with our own theme and helpers (filled buttons, cards,
  navigation bar and rail), not stock widgets. Screens must take colours from the theme.
- **Accessibility:** AccessKit is enabled on desktop.
- **Risks to check in the spike before M6:** iOS (eframe has no first-party iOS launcher; a winit
  iOS shell is needed), background audio on Android and iOS, soft keyboard and IME on Android, and
  EPUB rendering quality in egui. The fallback for the reader view alone is still a system WebView
  (ADR needed).
- Alternatives reconsidered: Slint (licence), Dioxus/Tauri (WebView), iced (weaker on mobile),
  Flutter with a Rust core (Dart UI).
