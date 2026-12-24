# Releasing the DipTrade Python SDK

This document is for package maintainers. Publishing is handled by
`.github/workflows/publish_to_pypi.yml` when a GitHub Release is published.

## Official publisher

DipTrade publishes `dipcoin-client` from its GitHub organization. The existing PyPI project uses the following Trusted Publisher configuration. [Company repository](https://github.com/dipcoinlab/diptrade-perp-client-python) · [PyPI project](https://pypi.org/project/dipcoin-client/)

| Setting | Value |
| --- | --- |
| GitHub owner | `dipcoinlab` |
| GitHub repository | `diptrade-perp-client-python` |
| Workflow filename | `publish_to_pypi.yml` |
| GitHub environment | `pypi` |

The workflow authenticates to PyPI with a short-lived GitHub Actions OIDC token.

## Prepare a release

1. Update the version in `pyproject.toml`.
2. Update the release notes in `README.md`.
3. Create a clean Python 3.11 environment and verify the package locally:

   ```bash
   python3.11 -m venv .release-venv
   source .release-venv/bin/activate
   python -m pip install --upgrade pip setuptools wheel build twine
   python -m pip install --editable .
   python -m unittest discover -s tests -v
   python -m build
   python -m twine check dist/*
   ```

4. Submit a pull request against the company repository and merge the reviewed release commit into `main`.

For version `1.4.1`, create and push the tag from the release commit:

```bash
git switch main
git pull --ff-only
git tag -a v1.4.1 -m "Release v1.4.1"
git push origin v1.4.1
```

## Publish the GitHub Release

1. Open the repository's **Releases** page on GitHub.
2. Select **Draft a new release**.
3. Choose the `v1.4.1` tag.
4. Set the release title to `v1.4.1` and add the release notes.
5. Select **Publish release**.

Publishing the release triggers the PyPI workflow. It runs the tests, builds
and checks the source distribution and wheel, then publishes `dipcoin-client`
to PyPI through Trusted Publishing.

After the workflow succeeds, open each file on the PyPI release page. Under **Provenance**, verify the company repository, `.github/workflows/publish_to_pypi.yml`, and the release tag. Update the OpenAPI installation instructions to the published version and link its successful workflow run.

Do not reuse a version that has already been uploaded to PyPI. If publishing
fails after an artifact was uploaded, increment the version and create a new
tag and GitHub Release.
