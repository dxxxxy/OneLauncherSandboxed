# OneLauncherSandboxed

A fork of [Polyfrost/OneLauncher](https://github.com/Polyfrost/OneLauncher) that runs every Minecraft instance in an OS sandbox and keeps the account token out of the game. Pure Rust Cargo workspace (edition 2024, Freya UI).

## Commands

- Run: `cargo run -p oneclient_app`
- Check: `cargo check -p oneclient_app`
- What CI tests: `cargo test -p oneclient_broker -p oneclient_sandbox -p oneclient_auth -p oneclient_cluster -p oneclient_core`
- What CI lints: `cargo clippy -p oneclient_broker -p oneclient_sandbox --all-targets -- -D warnings`
- Agent jar check, after touching `packages/oneclient_broker/agent` (JDK 25): `python3 packages/oneclient_broker/agent/build.py --check`
- `LNK1104` on Windows usually means rust-analyzer holds a DLL in `target/`. Use `CARGO_TARGET_DIR=target/cli`.

## Rules

- **Never run `cargo fmt` on a crate or the workspace.** The repo isn't rustfmt-clean, so it rewrites unrelated files. Format only files that were clean before your change: `rustfmt --edition 2024 --config skip_children=true <file>`.
- Small commits, [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/).
- Push to `main` here. **Never push `feat/unparalleled-security` in any of the forks**, and don't open PRs to Polyfrost: they don't accept fully AI-written ones.
- Keep differences from upstream small. Prefer new files (`sandboxed_*.yml`) to editing Polyfrost's: every edit is a merge conflict later.
- Don't run third-party mods outside the sandbox.

## Where things are

All under `packages/`:

- `oneclient_sandbox`: the sandbox. AppContainer on Windows, bubblewrap or Landlock on Linux, Seatbelt on macOS.
- `oneclient_broker`: keeps the real Minecraft token and adds it to allowed requests only.
- `oneclient_core`: launching, clusters, sharing. `src/security/` connects the sandbox and broker to it.
- `oneclient_content`: mod providers, the artifact store and bundles.
- `oneclient_app`: the UI.

A "cluster" in code is an instance in the UI.

## The three forks

| Fork | Branch | Release tag |
|------|--------|-------------|
| OneLauncherSandboxed | `main` | `oneclient-<version>` |
| [PolyPlusSandboxed](https://github.com/dxxxxy/PolyPlusSandboxed) | `main` | `v<version>` |
| [OneConfigSandboxed](https://github.com/dxxxxy/OneConfigSandboxed) | `v1` | `v<version>` |

- **Updating:** merge upstream into the branch above (merge, don't rebase).
- **Releases** use Polyfrost's versions, one per version. Pushing a version with no release yet publishes it, so fixes made only here wait for Polyfrost's next version.
- **Bundles:** `sandboxed_bundles.yml` runs hourly and republishes Polyfrost's bundles on GitHub Pages with our Poly+ and OneConfig, read from the mod forks' latest releases. Deleting those releases or their `builds.json` breaks installs.
- Disabled in the repo settings: OneClient Nightly, OneClient Release Build, Nix Updater, Crowdin. GitHub doesn't list `flatpak_publish.yml` here; use `sandboxed_flatpak.yml`.

## Tests and CI

- The launcher folder is set once per test process, but each test has its own database. Tests in one file therefore share files and cluster ids: lock, or write to a temporary file and rename.
- A macOS job that is cancelled with no steps got no machine from GitHub. `sandboxed_retry.yml` runs it again.
