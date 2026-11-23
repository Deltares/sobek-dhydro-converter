# How to Use Pixi

!!! info "Who this is for"
    **Developers who want to install the project, run tests, or update
    dependencies**, and maintainers who keep the CI environments reproducible.
    Run the commands below from the repository root.

[Pixi](https://pixi.sh/) manages the project's environments, dependencies, and
tasks. This repository declares its configuration in `pyproject.toml` and
records resolved dependency versions in `pixi.lock`. Pixi installs environments
under `.pixi/`, separate from your system Python.

---

## How Pixi Differs from a Plain Python Environment

|                       | Plain Python environment             | Pixi                                                  |
|-----------------------|--------------------------------------|-------------------------------------------------------|
| Configuration         | Often several files and commands     | `pyproject.toml` defines dependencies and tasks        |
| Reproducibility       | Depends on how packages are pinned   | `pixi.lock` records resolved packages for each environment and platform |
| Python versions       | Installed and managed separately     | Named environments select the required Python version |
| Running commands      | Activate the environment first       | `pixi run` runs a task in the selected environment    |

Commit `pyproject.toml` and `pixi.lock` together when dependency changes update
the lockfile. Do **not** commit the local `.pixi/` environments.

---

## 1. Install Pixi

On Windows, install Pixi using the
[Windows installer](https://github.com/prefix-dev/pixi/releases/latest/download/pixi-x86_64-pc-windows-msvc.msi)
or use the command in the [Pixi installation guide](https://pixi.sh/latest/installation/).
The installation guide also covers Linux and other installation methods.

Restart your terminal after installation, then check the version:

```powershell
pixi --version
```

CI pins its Pixi version in the GitHub Actions workflow. When investigating
lockfile errors, use the same Pixi version locally as the affected workflow.

---

## 2. Install an Environment

From the repository root:

```powershell
pixi install -e dev
```

This installs the project and development dependencies in the `dev`
environment. Pixi also installs the required Python version; a separate system
Python installation is not needed.

| Environment | Purpose |
|-------------|---------|
| `default`   | Project runtime dependencies with Python 3.12 |
| `dev`       | Development dependencies with Python 3.12 |
| `docs`      | Documentation dependencies |
| `py311`     | Development dependencies with Python 3.11 |
| `py312`     | Development dependencies with Python 3.12 |
| `py313`     | Development dependencies with Python 3.13 |
| `py314`     | Development dependencies with Python 3.14 |

To install a specific Python version's environment, replace `dev` with its
name, for example `pixi install -e py314`.

---

## 3. Run Tests and Tasks

Use `pixi run -e <environment> <task>` to run a task without activating a
shell manually. Pixi installs the environment if needed.

```powershell
pixi run -e dev unit          # unit tests with coverage
pixi run -e dev integration   # integration tests
pixi run -e dev e2e           # end-to-end tests
pixi run -e dev test          # all tests
```

To run unit tests using a specific Python version:

```powershell
pixi run -e py314 unit
```

Other tasks are defined under `[tool.pixi.tasks]` in `pyproject.toml`. For
example, `pixi run -e dev build-dist` builds the source distribution and wheel.
To run an executable that is not a named task, use the same pattern:

```powershell
pixi run -e dev python --version
```

---

## 4. Add or Update Dependencies

Project runtime dependencies are declared in `[project.dependencies]`;
development and documentation dependencies are in the corresponding
`[dependency-groups]` entries.

For example, to add a PyPI dependency for development:

```powershell
pixi add --pypi --feature dev <package-name>
```

To add a runtime dependency instead, omit `--feature dev`. Review the changes to
both `pyproject.toml` and `pixi.lock` before committing them. Use `--pypi` for
PyPI dependencies, matching the existing project dependency declarations.

To update resolved versions within the constraints in `pyproject.toml`:

```powershell
pixi update <package-name>   # update one package
pixi update                  # update all compatible packages
```

An update can change more than one locked package because dependencies may
need to be resolved together. Review the lockfile diff before committing.

---

## 5. Maintain the Lockfile

After manually changing dependency declarations or environment configuration,
regenerate the lockfile:

```powershell
pixi lock
git diff -- pyproject.toml pixi.lock
```

`pixi lock` resolves the workspace and updates `pixi.lock` without installing
the environments. Commit both files if they changed, then push them together so
CI checks out the matching manifest and lockfile.

To check the lockfile without writing changes:

```powershell
pixi lock --check
```

CI uses locked installation to reject a lockfile that does not match the
workspace. To reproduce the Python 3.14 installation check locally:

```powershell
pixi install -e py314 --locked
```

If you see **"lock file not up-to-date with the workspace"**, check that:

1. The updated `pyproject.toml` **and** `pixi.lock` were committed and pushed.
2. The Pixi version used locally matches the version configured by the
   failing CI workflow.
3. `pixi lock` has been run after the latest manifest changes.

If the error persists, run `pixi install -e py314 --locked -vv` for more
details. Do not use `--frozen` to hide the mismatch: it installs from the
lockfile without checking that it matches the manifest.

---

## Notes

- The workspace declares `win-64` and `linux-64` platforms. Other platforms
  are not currently configured.
- The project is installed as an editable dependency, so source changes are
  available in the environment without rebuilding the package.
- `pixi run` may update the lockfile when the workspace changes; review
  `git diff -- pixi.lock` before committing.

---

## References

- Pixi documentation: <https://pixi.sh/>
- Pixi installation: <https://pixi.sh/latest/installation/>
