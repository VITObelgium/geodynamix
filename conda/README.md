# Conda packages

The [Conda build workflow](../.github/workflows/conda-build.yml) builds Linux,
Windows, and Apple Silicon macOS (`osx-arm64`) packages with Pixi. Branch
pushes build without publishing.
Pushing a `vX.Y.Z` tag publishes each successful build directly to
[`VITO-RMA/conda-channel`](https://github.com/VITO-RMA/conda-channel) on `main`,
the same channel used by `infra-rs`.

Before tagging, set `[package].version` in `pixi.toml` to `X.Y.Z`. The publishing
step checks the version in each built package, regenerates the channel index,
and retries if another publisher pushes first. It does not overwrite packages
with different contents at an existing filename, so rebuilding an already
published tag may fail if the resulting archive differs.

Configure `CONDA_CHANNEL_TOKEN` as a GitHub Actions secret available to
`geodynamix`. Use a fine-grained PAT scoped to `VITO-RMA/conda-channel` with
**Contents: Read and write**. The token must be allowed to push to `main`;
the source repository's `GITHUB_TOKEN` cannot write to the channel repository.