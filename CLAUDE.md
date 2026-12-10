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

## How the protection works

Most Minecraft malware is a mod that copies the session token, browser cookies and Discord token. Two independent layers stop that:

- **Token broker:** every launch with a Microsoft account, even with the sandbox off.
- **OS sandbox:** on by default, per instance.

Mods share the game's process, so neither layer separates one mod from another. They separate all mods from the user. `protect_launch` in `oneclient_core/src/game/launch.rs` sets both up.

### Tokens: `oneclient_broker`

1. The launcher starts the game with a random fake token. The real one never enters the game's process.
2. The launcher adds its Java agent, `oneclient-agent.jar`, to the game. The agent sends requests for Mojang and Microsoft account hosts to the launcher instead of the network: named pipes on Windows, FIFOs on Unix. It authenticates with a per-launch key from the environment, never the command line.
3. The launcher checks each request against an allowlist (`policy.rs`), swaps the fake token for the real one and sends it on.

**The agent is not trusted.** It runs inside the game, so a mod can bypass it, and then all that mod can do is fail to reach Mojang. Never put a security decision in the agent.

| Request | Answer |
|---------|--------|
| Gameplay: joins from the game, certificates, friends, playing on Realms | Allowed |
| Skin and cape changes | Per-instance rule, allowed by default |
| Name changes | Per-instance rule, denied by default |
| Realm changes, purchases, redeeming codes, account settings | Always asks |
| A mod signing in with the account (as Essential does) | Asks once per jar, remembered by SHA-256 |
| Signing in to a second server while still on one | Asks (not on macOS) |
| Password sign-ins, joining as another account | Refused, raises an alarm |
| Anything not listed in `policy.rs` | Refused |

**Tokens on disk** (`oneclient_auth/src/vault`) are in the OS credential store, not `auth.json`, which keeps only the account records. Windows uses DPAPI, macOS the Keychain. Linux keeps a random pad in the Secret Service and the XORed secret in a file the sandbox hides, because a game under Landlock can still reach the keyring. If the store is unreachable, secrets go to a file only the user can read until it's back.

### Sandbox: `oneclient_sandbox`

The game can read and write its instance and game folders, read the launcher's runtime files (Java, libraries, assets, mods), and use folders the user shares in the Security tab. Its environment is cleaned, since the launcher's own may hold secrets.

- **Windows:** one AppContainer per instance, plus a job object. Mods are hardlinks into a shared store and hardlinks share one ACL, so they're protected before access is granted; otherwise one instance could edit every instance's copy.
- **Linux:** bubblewrap with a private view of the files and no D-Bus. Falls back to Landlock, which protects less, where bubblewrap is missing or blocked (Ubuntu 23.10+). With `pasta` installed the game also can't reach servers on this computer. Inside OneClient's Flatpak it uses the portal instead.
- **macOS:** a Seatbelt profile through `sandbox-exec`.

Rules that are easy to break:

- **What isn't covered is reported,** through `Protection` (`Full`, `Partial` with reasons, `Off`), which the Security tab shows. Don't claim more than the backend does.
- **Security settings live in the launcher's folder, never in the instance,** or a game could switch off its own sandbox.
- **An unsandboxed instance won't start in a folder a sandboxed one could write to** (`security/reach.rs`): a mod could leave code there for it to run.
- **Sensitive folders are refused,** both as shared folders and as game folders (`sensitive.rs`): browser data, other launchers' logins, the whole home folder.

### What sandboxed games still need from the desktop

The launcher does these for them: file pickers, links and folders, trash and reveal, drag and drop, Discord rich presence and account switching. Mods call `org.polyfrost.oneclient.agent.api.OneClientSandbox`, which the agent puts on the boot class path. PolyPlusSandboxed and OneConfigSandboxed use it. For versions of those mods without our changes, the agent rewrites the same calls as they load.

Discord is a relay on purpose: its real IPC endpoint lets any program sign in as the user.

### Known gaps

- A sign-in request holds only a hash, so the launcher can't tell which server a mod signs in to. An allowed mod can sign in anywhere.
- `POLYPLUS_TOKEN`, Poly+'s own API token, is in the game's environment, where any mod can read it. It isn't the Minecraft token.
- Everything inside an instance, including other mods' logins, is readable by its mods.
- X11 lets any window read other windows' input.
- The check for mods on neither Modrinth nor CurseForge (`security/mods.rs`) only informs.

### Testing it

- Token rules, plus attacks over the real pipes: `cargo test -p oneclient_broker`
- What a sandboxed process can reach: `cargo test -p oneclient_sandbox --test escape` (Windows) or `--test escape_unix` (Linux, macOS)
- A real game, no sign-in needed: `cargo run -p oneclient_core --example sandbox_launch -- 1.21.4`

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
