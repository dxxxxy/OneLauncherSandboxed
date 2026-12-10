> [!NOTE]
> **OneLauncherSandboxed is an unofficial fork of [Polyfrost/OneLauncher](https://github.com/Polyfrost/OneLauncher).** Polyfrost doesn't make or support it, so please report problems here, not to them. It follows upstream's `main` and adds:
>
> - **A sandbox for every game.** An instance sees only its own folder; it can't read the rest of your files, start other programs or reach services on your computer. It uses AppContainer on Windows, bubblewrap or Landlock on Linux and Seatbelt on macOS, and each instance can turn it off or share extra folders in its new **Security** tab.
> - **Your Minecraft token stays out of the game.** The game gets a stand-in token, and the launcher adds the real one only to requests sent to Mojang and Microsoft. A mod that wants to sign in to its own service with your account has to ask you first, once per mod file.
> - **Bundles with sandbox-aware Poly+ and OneConfig.** Bundles come from this fork's copy of Polyfrost's bundles (remade by the [Sandboxed bundles](https://github.com/dxxxxy/OneLauncherSandboxed/actions/workflows/sandboxed_bundles.yml) workflow), which swaps in the builds of [PolyPlusSandboxed](https://github.com/dxxxxy/PolyPlusSandboxed) and [OneConfigSandboxed](https://github.com/dxxxxy/OneConfigSandboxed) so their account switching and file pickers work in the sandbox.
>
> **Download it from [this fork's releases](https://github.com/dxxxxy/OneLauncherSandboxed/releases/latest).** The links under Installing below are Polyfrost's, without the sandbox. Versions match Polyfrost's. The builds aren't code-signed, so Windows SmartScreen and macOS Gatekeeper warn the first time you open them.

<div align="center">

<img src=".github/media/RepoBanner.png" alt="Repository Banner" />

# OneClient  |  OneLauncher
The monorepo containing the code for OneLauncher, OneClient, and their core backend.

OneClient is a Minecraft client featuring fully 100% open-source components, offering many packaged and pre-configured mods in one click.

</div>

## Installing

You can install the latest release of OneClient from our website: [https://polyfrost.org/projects/oneclient](https://polyfrost.org/projects/oneclient)
as well as our [GitHub releases](https://github.com/Polyfrost/OneLauncher/releases/latest).

| Windows (x86_64 & ARM64) | macOS (Intel & Apple Silicon) | Linux (x86_64)                                          |
|--------------------------|-------------------------------|---------------------------------------------------------|
| Installer 🔄      | DMG 🔄                        | AppImage 🔄                                             |
|                  | App Bundle 🔄                 | DEB                                                     |
|                  |                               | RPM                                                     |
|                  |                               | *[RPM (COPR)](https://copr.fedorainfracloud.org/coprs/polyfrost/OneClient/) 🔄 |
|                  |                               | [AUR](https://aur.archlinux.org/packages/oneclient-bin)|
|                  |                               | Flatpak|

> 🔄 = Has support for autoupdating built-in

<details>

<summary><h3>Flatpak Installation</h3></summary>

On most big distros, you can just double-click the .flatpak file to install it. You can also:
1. First, navigate to the folder the .flatpak was downloaded in: (e.g. Downloads)
```
cd Downloads
```
2. You can then install the package: (change filename with the one you downloaded)
```
flatpak install ./OneClient_2.11.0_linux_x86_64.flatpak 
```
</details>
<details>

<summary><h3>COPR Installation</h3></summary>

On supported distributions (RHEL, Fedora, etc.), you can make use of the Fedora COPR instead of using the AppImage or manually installing the RPM file.
1. First, you have to enable the repository:
```
sudo dnf copr enable polyfrost/OneClient
```
2. You can then install the package:
```
sudo dnf install oneclient-bin
```

</details>

## Contributing

We welcome contributions! Please read our [contributing guidelines](CONTRIBUTING.md) before getting started.


### Requirements

The project targets **Rust 1.97** or later. You can install Rust via [rustup](https://rustup.rs/).


### Building & Running

```sh
# Run the app
cargo run -p oneclient_app

# Build a release binary
cargo build -p oneclient_app --release
```


### Packaging / Releasing

Installers are produced with [**cargo-packager**](https://github.com/crabnebula-dev/cargo-packager)
(the standalone bundler spun out of the Tauri bundler). Config lives in
[`packages/oneclient_app/Cargo.toml`](./packages/oneclient_app/Cargo.toml) under
`[package.metadata.packager]`.

```sh
cargo install cargo-packager --locked

# Build the binary, then bundle it for the current OS:
cargo build --release -p oneclient_app
cargo packager --release -p oneclient_app --formats <targets>
#   Windows: nsis      macOS: app,dmg      Linux: deb,appimage
```


### Versioning

The workspace shares a single version, defined in the root [`Cargo.toml`](./Cargo.toml) under `[workspace.package]`.

Versions and release notes come from [Knope](https://knope.tech) change files in [`.changeset/`](./.changeset).
Add one per user-facing change with `knope document-change` (installed via `cargo install knope`). The
`OneClient Release Build` workflow consumes them, bumps the version, writes [`CHANGELOG.md`](./CHANGELOG.md),
and uses the new entry as the GitHub release body, which is what the launcher's changelog page shows.


## Code signing

This program uses free code signing provided by [SignPath.io](https://signpath.io?utm_source=foundation&utm_medium=github&utm_campaign=0install), and a certificate by the [SignPath Foundation](https://signpath.org?utm_source=foundation&utm_medium=github&utm_campaign=0install). We thank them very much to their contributions to OSS software!
