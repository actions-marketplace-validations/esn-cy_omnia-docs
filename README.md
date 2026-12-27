<!--suppress HtmlDeprecatedAttribute -->
<h1 align="center">
    <img src="./assets/images/logo.svg" width="200" alt="Omnia Docs Logo"/><br>
    Omnia Docs
</h1>

<p align="center">
    Build and deploy <a href="https://zensical.org/">Zensical</a> documentation sites from GitHub Wikis, with optional
    PHPDoc / Dokka API references, Kover test coverage reports, and automatic organisation documentation hub generation.
</p>

## Actions in This Repository

All actions are versioned together under the same release tags (`@v1`):

| Action | Documentation | Description |
|:-------|:--------------|:------------|
| `esn-cy/omnia-docs@v1` | [Root Action](#quick-start-github-action) | Builds the Zensical site from GitHub Wiki, merges PHPDoc/Dokka/Kover/PHPUnit artefacts, and optionally deploys to GitHub Pages. |
| `esn-cy/omnia-docs/detect-runner@v1` | [detect-runner/README.md](detect-runner/README.md) | Scans for SwiftPM or CocoaPods usage and outputs `macos-latest` or `ubuntu-latest` for Dokka/Kover jobs. |
| `esn-cy/omnia-docs/phpdoc@v1` | [phpdoc/README.md](phpdoc/README.md) | Sets up PHP, runs phpDocumentor, and uploads the `phpdoc-api` artefact. |
| `esn-cy/omnia-docs/phpunit@v1` | [phpunit/README.md](phpunit/README.md) | Sets up PHP with Xdebug/PCOV, installs Composer deps, runs PHPUnit HTML coverage, and uploads the `phpunit-coverage` artefact. |
| `esn-cy/omnia-docs/dokka@v1` | [dokka/README.md](dokka/README.md) | Sets up Java & Gradle (with macOS SwiftPM caching), runs Dokka, and uploads the `dokka-api` artefact. |
| `esn-cy/omnia-docs/kover@v1` | [kover/README.md](kover/README.md) | Sets up Java & Gradle (with macOS SwiftPM caching), runs Kover, and uploads the `kover-coverage` artefact. |
| `esn-cy/omnia-docs/hub@v1` | [hub/README.md](hub/README.md) | Scans public GitHub Pages repos in an organisation and generates a documentation hub landing page. |

## Features

* **GitHub Wiki to Zensical**: Clones your repository's GitHub Wiki (`Home.md` → `index.md`, falling back to
  `README.md` if no Wiki exists), rewrites `[[WikiLink]]` and relative Markdown links, and converts GitHub blockquote
  alerts (`> [!NOTE]`, `> [!TIP]`, `> [!IMPORTANT]`, `> [!WARNING]`, `> [!CAUTION]`) into Zensical admonitions.
* **Shared Theme Defaults**: Merges typography (`Lato` + `JetBrains Mono`), light/dark colour palettes, and Markdown
  extensions from [templates/zensical.base.toml](templates/zensical.base.toml) unless overridden in your
  `zensical.toml`.
* **Automatic Changelog & Navigation**: Generates `Changelog.md` from git tags and commit history (when `repo_url` is
  set) and builds the navigation tree (`Home`, top-level pages, `User Manual`, `Developer Guide`, other sections,
  `Changelog`, `API Reference`, and `Test Coverage`) unless a custom `nav` is defined.
* **API Reference & Coverage Integration**: Built-in `PHPDoc` generation, invisible `<!-- api-ref -->` comment
  expansion for PHPDoc and Dokka v2, and easy merging of pre-built `Dokka` and `Kover` outputs.
* **Organisation Documentation Hub**: Scans public organisation repositories with GitHub Pages enabled and a
  `docs/zensical.toml` file to generate a card directory landing page.
* **Flexible Deployment**: Deploy directly to GitHub Pages (`deploy: true`) or consume the `site_dir` output in your
  own deployment step.

---

## Quick Start (GitHub Action)

### 1. Add a minimal `docs/zensical.toml`

Shared theme settings, palettes, and extensions are merged automatically:

```toml
[project]
site_url = "https://your-org.github.io/your-repo/"
site_name = "Your Project Documentation"
site_description = "Documentation and API reference for Your Project."
site_author = "Your Organisation"
copyright = "Copyright &copy; 2026 Your Organisation"
repo_url = "https://github.com/your-org/your-repo"
repo_name = "your-org/your-repo"
```

> [!TIP]
> **Project Logo:** Place a square SVG logo at `assets/images/logo.svg` in your repository to use it in your site
> header, favicon, and organisation hub card. If omitted, Zensical's default icon is used (or pass `default_logo`).

### 2. Add `.github/workflows/docs.yml`

#### Build & Deploy to GitHub Pages

```yaml
name: Deploy Documentation

on:
  push:
    branches: [ main, master ]
  gollum:
  workflow_dispatch:

permissions:
  contents: read
  pages: write
  id-token: write

concurrency:
  group: pages
  cancel-in-progress: true

jobs:
  deploy:
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.docs.outputs.page_url }}
    steps:
      - uses: actions/checkout@v7
        with:
          fetch-depth: 0

      - id: docs
        uses: esn-cy/omnia-docs@v1
        with:
          deploy: true
```

#### Build-Only (Custom Deployment)

Omit `deploy: true` (default is `false`) and use the `site_dir` output:

```yaml
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
        with:
          fetch-depth: 0

      - id: docs
        uses: esn-cy/omnia-docs@v1

      - name: Inspect built site
        run: ls -la "${{ steps.docs.outputs.site_dir }}"
```

#### PHP + PHPDoc + PHPUnit Coverage

Place a `phpdoc.dist.xml` in your `docs/` directory and run `esn-cy/omnia-docs/phpdoc@v1` and
`esn-cy/omnia-docs/phpunit@v1` in parallel, then let `esn-cy/omnia-docs@v1` automatically merge both artefacts:

```yaml
jobs:
  build-phpdoc:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: esn-cy/omnia-docs/phpdoc@v1

  build-coverage:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: esn-cy/omnia-docs/phpunit@v1

  deploy:
    needs: [build-phpdoc, build-coverage]
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.docs.outputs.page_url }}
    steps:
      - uses: actions/checkout@v7
        with:
          fetch-depth: 0
      - id: docs
        uses: esn-cy/omnia-docs@v1
        with:
          api_engine: phpdoc
          coverage_engine: phpunit
          deploy: true
```

#### Parallel Dokka + Kover + Deploy (Multi-Job with Auto Runner Detection)

Use `esn-cy/omnia-docs/detect-runner@v1` to pick `macos-latest` only when SwiftPM or CocoaPods is detected (falling
back to `ubuntu-latest` otherwise), run `esn-cy/omnia-docs/dokka@v1` and `esn-cy/omnia-docs/kover@v1` in parallel, and
let `esn-cy/omnia-docs@v1` automatically download both artefacts and deploy on `ubuntu-latest`:

```yaml
name: Deploy Documentation

on:
  push:
    branches: [ main, master ]
  gollum:
  workflow_dispatch:

permissions:
  contents: read
  pages: write
  id-token: write

concurrency:
  group: pages
  cancel-in-progress: true

jobs:
  detect:
    runs-on: ubuntu-latest
    outputs:
      runner: ${{ steps.detect.outputs.runner }}
    steps:
      - uses: actions/checkout@v7
      - id: detect
        uses: esn-cy/omnia-docs/detect-runner@v1

  build-dokka:
    needs: [detect]
    runs-on: ${{ needs.detect.outputs.runner }}
    steps:
      - uses: actions/checkout@v7
      - uses: esn-cy/omnia-docs/dokka@v1

  build-kover:
    needs: [detect]
    runs-on: ${{ needs.detect.outputs.runner }}
    steps:
      - uses: actions/checkout@v7
      - uses: esn-cy/omnia-docs/kover@v1

  deploy:
    needs: [build-dokka, build-kover]
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.docs.outputs.page_url }}
    steps:
      - uses: actions/checkout@v7
        with:
          fetch-depth: 0

      - id: docs
        uses: esn-cy/omnia-docs@v1
        with:
          api_engine: dokka
          coverage_engine: kover
          deploy: true
```

*(If you generate Dokka or Kover in the same job instead of separate jobs, pass `api_dir` / `coverage_dir` directly.)*

#### Organisation Documentation Hub

Generate a landing page listing all public organisation repositories with GitHub Pages enabled and a
`docs/zensical.toml`:

```yaml
on:
  push:
    branches: [ main, master ]
  schedule:
    - cron: "0 4 * * *"
  workflow_dispatch:

permissions:
  contents: read
  pages: write
  id-token: write

jobs:
  deploy:
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.docs.outputs.page_url }}
    steps:
      - uses: actions/checkout@v7
        with:
          fetch-depth: 0

      - uses: esn-cy/omnia-docs/hub@v1
        with:
          domain: docs.example.org

      - id: docs
        uses: esn-cy/omnia-docs@v1
        with:
          clone_wiki: false
          deploy: true
```

---

## Action Inputs

| Input             | Default                                                                  | Description                                                                                      |
|:------------------|:-------------------------------------------------------------------------|:-------------------------------------------------------------------------------------------------|
| `docs_dir`        | `docs`                                                                   | Directory containing `zensical.toml`.                                                            |
| `api_engine`      | `none`                                                                   | API reference engine: `none`, `phpdoc`, or `dokka`.                                              |
| `coverage_engine` | `none`                                                                   | Test coverage engine: `none`, `kover`, or `phpunit`.                                             |
| `api_dir`         | `""`                                                                     | Optional local path to pre-built API reference files to copy into `<docs_dir>/site/api`.         |
| `api_artifact`    | `""`                                                                     | Artefact name to auto-download into `<docs_dir>/site/api` (defaults to `dokka-api` or `phpdoc-api`; set to `none` to skip). |
| `coverage_dir`    | `""`                                                                     | Optional local path to pre-built coverage report files to copy into `<docs_dir>/site/coverage`.  |
| `coverage_artifact` | `""`                                                                   | Artefact name to auto-download into `<docs_dir>/site/coverage` (defaults to `kover-coverage` or `phpunit-coverage`; set to `none` to skip). |
| `python_version`  | `3.13`                                                                   | Python version for Zensical.                                                                     |
| `default_logo`    | `""`                                                                     | Optional fallback SVG logo path if the repository has no `assets/images/logo.svg`.               |
| `clone_wiki`      | `true`                                                                   | Whether to clone the caller repository's GitHub Wiki into `<docs_dir>/.wiki`.                    |
| `token`           | `${{ github.token }}`                                                    | GitHub token used to clone the repository's GitHub Wiki.                                         |
| `deploy`          | `false`                                                                  | Whether to upload the GitHub Pages artifact and deploy directly to GitHub Pages.                 |

## Action Outputs

| Output     | Description                                                        |
|:-----------|:-------------------------------------------------------------------|
| `site_dir` | Path to the built static site directory (`<docs_dir>/site`).       |
| `page_url` | Deployed GitHub Pages URL (populated when `deploy` is `true`).     |

## Sub-Actions

### `detect-runner`

Detects SwiftPM (`Package.swift`, `swiftPMDependencies`, `spmForKmp`, `swiftklib`) or CocoaPods (`Podfile`, `*.podspec`,
`native.cocoapods`) and outputs `macos-latest` or `ubuntu-latest` so Dokka/Kover jobs only pay for macOS when needed.
See [detect-runner/README.md](detect-runner/README.md) for inputs and outputs.

### `phpdoc`

Sets up PHP with the required extensions, runs phpDocumentor, and uploads the `phpdoc-api` artefact automatically
picked up by `esn-cy/omnia-docs@v1`. See [phpdoc/README.md](phpdoc/README.md) for inputs and outputs.

### `phpunit`

Sets up PHP with Xdebug or PCOV, caches and installs Composer dependencies, runs PHPUnit HTML code coverage, and uploads
the `phpunit-coverage` artefact automatically picked up by `esn-cy/omnia-docs@v1`. See
[phpunit/README.md](phpunit/README.md) for inputs and outputs.

### `dokka`

Sets up Java & Gradle (with macOS SwiftPM caching), runs Dokka, and uploads the `dokka-api` artefact automatically
picked up by `esn-cy/omnia-docs@v1`. See [dokka/README.md](dokka/README.md) for inputs and outputs.

### `kover`

Sets up Java & Gradle (with macOS SwiftPM caching), runs Kover, and uploads the `kover-coverage` artefact automatically
picked up by `esn-cy/omnia-docs@v1`. See [kover/README.md](kover/README.md) for inputs and outputs.

### `hub`

Scans public repositories in a GitHub organisation with GitHub Pages and `docs/zensical.toml`, fetches their logos, and
generates a card-directory landing page for `esn-cy/omnia-docs@v1`. See [hub/README.md](hub/README.md) for inputs and
outputs.

---

## Wiki `<!-- api-ref -->` Blocks

Invisible HTML comment blocks in Wiki pages remain hidden on GitHub Wiki and are expanded by
[prepare_wiki.py](scripts/prepare_wiki.py) into Zensical `API Reference` admonitions linking directly into the
generated API docs:

**Dokka (`api_engine: dokka`):**

```markdown
<!-- api-ref
omnia-ui:org.esncy.omnia.library.ui.status.Status | Core status interface
omnia-auth:org.esncy.omnia.library.auth.TokenViewModel#startLogin | Starts a PKCE login flow
-->
```

**PHPDoc (`api_engine: phpdoc`):**

```markdown
<!-- api-ref
Drupal\omnia\Service\StripeService | Core Stripe wrapper
Drupal\omnia\Service\StripeService::createPaymentIntent() | Creates a PaymentIntent
-->
```

---

## License

Licensed under the [GNU General Public Licence v3.0](LICENSE).
