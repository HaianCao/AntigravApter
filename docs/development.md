# Development

For people who work on AntigravApter itself. [CONTRIBUTING.md](https://github.com/HaianCao/AntigravApter/blob/main/CONTRIBUTING.md) has the setup, the checks and the rules for pull requests.

## Trying the installer safely

- `-NoPathChanges` / `--no-path-changes` leaves your `PATH` alone. Also point `APPDATA` and `LOCALAPPDATA` (or `HOME`) to a temporary folder.
- `-ProtovertaWheel PATH` / `--protoverta-wheel PATH` installs a Protoverta build that is not released yet.

## How the Windows installer works

Everything is in `%LOCALAPPDATA%\Programs\antigravapter`:

```text
bin/agy-ca.exe      starts the current version; PATH points here
bin/launcher.json       format and checksum of the starter
current.txt             ID of the current version
environments/<ID>/      one Python environment per installed version
install.lock            prevents two installers at the same time
```

1. The installer creates a new environment and installs AntigravApter and Protoverta into it. Existing environments are never changed.
2. It checks the result with `pip check` and by starting the program.
3. Only then does it replace `current.txt`, in one step.

If anything fails before the last step, the old version stays in use. Sessions that are running keep the version they started with, so old environments are kept until you uninstall.

To go back to an earlier version by hand, load `scripts/install-environment.ps1`, take the lock with `Open-AdapterInstallLock ROOT` and call `Set-AdapterCurrentEnvironment ROOT ID`. Settings are not changed.

## Versions of Antigravity CLI

At start, AntigravApter runs `agy --version`. Versions before 1.6.0 are refused, because they cannot run without the shared server. An unknown version is used as it is. The limit is in `src/antigravapter/harness.py`.
