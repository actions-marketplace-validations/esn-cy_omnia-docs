# Omnia Docs - Build Kover (`esn-cy/omnia-docs/kover`)

Sets up Java and Gradle (with automatic SwiftPM caching on macOS runners), generates a Kover HTML test coverage report,
and uploads it as a workflow artefact ready to be consumed by `esn-cy/omnia-docs@v1`.

## Usage

```yaml
jobs:
  build-kover:
    runs-on: ubuntu-latest # or ${{ needs.detect.outputs.runner }} with detect-runner@v1
    steps:
      - uses: actions/checkout@v7
      - uses: esn-cy/omnia-docs/kover@v1
```

### Custom Gradle Task or Output Directory

```yaml
      - uses: esn-cy/omnia-docs/kover@v1
        with:
          task: ":koverHtmlReport"
          java_version: "21"
          output_dir: "build/reports/kover/html"
          artifact_name: "kover-coverage"
```

## Inputs

| Input               | Default               | Description                                                 |
|:--------------------|:----------------------|:------------------------------------------------------------|
| `task`              | `:koverHtmlReport`    | Gradle Kover HTML task to run.                              |
| `java_version`      | `21`                  | JDK version to install.                                     |
| `java_distribution` | `temurin`             | JDK distribution for `actions/setup-java`.                  |
| `output_dir`        | `docs/site/coverage`  | Path where Kover writes its HTML report.                    |
| `artifact_name`     | `kover-coverage`      | Artefact name to upload when `upload_artifact` is `true`.   |
| `upload_artifact`   | `true`                | Whether to upload `output_dir` as a workflow artefact.      |
| `retention_days`    | `1`                   | Artefact retention period in days.                          |
| `cache_swiftpm`     | `true`                | Cache SwiftPM downloads when running on macOS runners.      |
| `docs_dir`          | `docs`                | Directory containing `zensical.toml` for theme metadata.    |
| `apply_theme`       | `true`                | Apply the shared Dokka-matched header, dark mode, and CSS.  |
| `has_api`           | `true`                | Include an API link in the Kover top navigation bar.        |
| `token`             | `${{ github.token }}` | GitHub token exposed as `GITHUB_TOKEN` during Gradle build. |

## Outputs

| Output          | Description                              |
|:----------------|:-----------------------------------------|
| `artifact_name` | Name of the uploaded Kover artefact.     |
| `output_dir`    | Path to the generated Kover HTML report. |
