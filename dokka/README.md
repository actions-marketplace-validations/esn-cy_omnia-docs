# Omnia Docs - Build Dokka (`esn-cy/omnia-docs/dokka`)

Sets up Java and Gradle (with automatic SwiftPM caching on macOS runners), generates Dokka HTML API documentation, and
uploads it as a workflow artefact ready to be consumed by `esn-cy/omnia-docs@v1`.

## Usage

```yaml
jobs:
  build-dokka:
    runs-on: ubuntu-latest # or ${{ needs.detect.outputs.runner }} with detect-runner@v1
    steps:
      - uses: actions/checkout@v7
      - uses: esn-cy/omnia-docs/dokka@v1
```

### Custom Gradle Task or Output Directory

```yaml
      - uses: esn-cy/omnia-docs/dokka@v1
        with:
          task: ":dokkaHtmlMultiModule"
          java_version: "21"
          output_dir: "build/dokka/htmlMultiModule"
          artifact_name: "dokka-api"
```

## Inputs

| Input               | Default                         | Description                                                 |
|:--------------------|:--------------------------------|:------------------------------------------------------------|
| `task`              | `:dokkaGeneratePublicationHtml` | Gradle Dokka HTML task to run.                              |
| `java_version`      | `21`                            | JDK version to install.                                     |
| `java_distribution` | `temurin`                       | JDK distribution for `actions/setup-java`.                  |
| `output_dir`        | `docs/site/api`                 | Path where Dokka writes its HTML output.                    |
| `artifact_name`     | `dokka-api`                     | Artefact name to upload when `upload_artifact` is `true`.   |
| `upload_artifact`   | `true`                          | Whether to upload `output_dir` as a workflow artefact.      |
| `retention_days`    | `1`                             | Artefact retention period in days.                          |
| `cache_swiftpm`     | `true`                          | Cache SwiftPM downloads when running on macOS runners.      |
| `docs_dir`          | `docs`                          | Directory containing `zensical.toml` for theme metadata.    |
| `apply_theme`       | `true`                          | Apply the shared Omnia Docs Dokka CSS and topnav links.     |
| `has_coverage`      | `true`                          | Include a Coverage link in the Dokka top navigation bar.    |
| `token`             | `${{ github.token }}`           | GitHub token exposed as `GITHUB_TOKEN` during Gradle build. |

## Outputs

| Output          | Description                            |
|:----------------|:---------------------------------------|
| `artifact_name` | Name of the uploaded Dokka artefact.   |
| `output_dir`    | Path to the generated Dokka HTML output. |
