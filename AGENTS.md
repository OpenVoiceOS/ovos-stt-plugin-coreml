# AGENTS.md: ovos-stt-plugin-coreml

An OpenVoiceOS speech-to-text plugin that runs CTC, RNN-T and TDT models with Apple CoreML.
The default branch is `dev`.

## Map

| Path | Content |
|---|---|
| `ovos_stt_plugin_coreml/__init__.py` | `CoremlSTT`: model selection, download, loading and decoding |
| `ovos_stt_plugin_coreml/lm.py` | ARPA bigram language model and CTC beam search |
| `ovos_stt_plugin_coreml/version.py` | version block that the release workflow edits |
| `setup.py` | package metadata and the `opm.stt` entry point `ovos-stt-plugin-coreml` |
| `requirements.txt` | a second dependency list, which `setup.py` does not read |
| `scripts/` | model conversion, compression and manual checks, outside the package |
| `docs/` | user pages and `check_examples.py` |

## Build and test

`.github/workflows/build_tests.yml` calls `build-tests.yml` of `OpenVoiceOS/gh-automations`.
The `python_versions` input of that call sets the Python versions.
It gives no `test_path`, so it builds and installs the package and runs no test.
The build step is:

```bash
uv build
```

The repository has no test suite and no lint workflow. The files in `scripts/` are manual tools.

Check the pages against the source with the standard library only:

```bash
python3 docs/check_examples.py
```

No workflow runs this check.

## Rules

- Do not edit `version.py`. `release_workflow.yml` publishes an alpha when a pull request is merged into `dev`.
- Keep the `# START_VERSION_BLOCK` and `# END_VERSION_BLOCK` markers. `setup.py` reads the block.
- `conventional-label.yml` labels a pull request from its conventional title.
- `coremltools` and `numpy` are imported at module level, and `setup.py` does not declare them.
- Inference needs macOS.
- When you change a config key, a default, a default model or a script option, change the pages too.
