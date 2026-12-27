# Omnia Docs - Detect Runner (`esn-cy/omnia-docs/detect-runner`)

Scans a repository for **Swift Package Manager (SwiftPM)** or **CocoaPods** usage and outputs `macos-latest` or
`ubuntu-latest`, allowing downstream Dokka and Kover jobs to run on Linux whenever macOS is not required.

## What It Detects

* **SwiftPM**: `Package.swift`, `Package.resolved`, `swiftPMDependencies`, `spmForKmp`, `swiftklib`,
  `swiftPackageConfig`.
* **CocoaPods**: `Podfile`, `Podfile.lock`, `*.podspec`, `kotlin("native.cocoapods")`,
  `org.jetbrains.kotlin.native.cocoapods`, `cocoapods {`.

Build and lock directories (`.build`, `.git`, `.gradle`, `.idea`, `.omnia-docs`, `.swiftpm-locks`, `.venv`, `build`,
`node_modules`, `vendor`) are ignored.

## Usage

```yaml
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
```

## Inputs

| Input               | Default         | Description                                                            |
|:--------------------|:----------------|:-----------------------------------------------------------------------|
| `working_directory` | `.`             | Repository directory to scan for SwiftPM or CocoaPods configuration.   |
| `macos_runner`      | `macos-latest`  | Runner label to output when SwiftPM or CocoaPods is detected.          |
| `linux_runner`      | `ubuntu-latest` | Runner label to output when neither SwiftPM nor CocoaPods is detected. |

## Outputs

| Output           | Description                                                           |
|:-----------------|:----------------------------------------------------------------------|
| `runner`         | Recommended GitHub Actions runner label (`macos-latest`/`ubuntu-latest`). |
| `uses_spm`       | `true` if SwiftPM was detected, otherwise `false`.                    |
| `uses_cocoapods` | `true` if CocoaPods was detected, otherwise `false`.                  |
| `reason`         | Summary of detected files or Gradle configs.                          |
