# Models

<!-- agent-hint
covers: default model for each language, model variants, sources of the models
source: ovos_stt_plugin_coreml/__init__.py, scripts/quantize_nvidia_parakeet.py, scripts/validate_hf_models.sh
generated: no
verify: python3 docs/check_examples.py
see: configuration.md
-->

This page shows the model that the plugin loads for each language. It also shows where the models come from.

## Default model for each language

The plugin uses a default model when the configuration has no `repo_id` and no `metadata` key.
It reads the part of the language tag before the first `-`, in lower case. For `pt-BR`, that part is `pt`.

A language that has no default model gets the English model. The plugin then gives a Python warning.
For such a language, set `repo_id` or `metadata` to a model that you select.

| Language | Default repository |
|---|---|
| pt-PT | `OpenVoiceOS/parakeet-tdt-0.6b-portuguese-coreml-int8` |
| pt-BR | `OpenVoiceOS/parakeet-tdt-0.6b-portuguese-coreml-int8` |
| es-CO | `OpenVoiceOS/parakeet-rnnt-1.1b-es-coreml-int8` |
| fr-FR | `OpenVoiceOS/parakeet-tdt-0.6b-v3-coreml-int8` |
| it-IT | `OpenVoiceOS/parakeet-tdt-0.6b-v3-coreml-int8` |
| de-DE | `OpenVoiceOS/parakeet-tdt-0.6b-v3-coreml-int8` |
| nl-NL | `OpenVoiceOS/parakeet-tdt-0.6b-dutch-coreml-int8` |
| da-DK | `OpenVoiceOS/parakeet-rnnt-110m-da-coreml-int8` |
| kab | not supported: English model |
| hi-IN | not supported: English model |
| bn-IN | not supported: English model |
| mwr | not supported: English model |
| bg | `OpenVoiceOS/parakeet-tdt-0.6b-v3-coreml-int8` |
| ca | `OpenVoiceOS/stt-ca-es-conformer-transducer-large-coreml-int8` |
| cs | `OpenVoiceOS/parakeet-tdt-0.6b-v3-coreml-int8` |
| el | `OpenVoiceOS/parakeet-tdt-0.6b-v3-coreml-int8` |
| en | `OpenVoiceOS/parakeet-tdt-ctc-110m-coreml-int8` |
| et | `OpenVoiceOS/parakeet-tdt-0.6b-estonian-coreml-int8` |
| eu | `OpenVoiceOS/stt-eu-conformer-transducer-large-v2-coreml-int8` |
| fi | `OpenVoiceOS/parakeet-tdt-0.6b-v3-coreml-int8` |
| gl | `OpenVoiceOS/stt-los-conformer-transducer-large-coreml-int8` |
| hr | `OpenVoiceOS/parakeet-tdt-0.6b-v3-coreml-int8` |
| hu | `OpenVoiceOS/parakeet-tdt-0.6b-v3-coreml-int8` |
| ja | `OpenVoiceOS/parakeet-tdt-ctc-0.6b-ja-coreml-int8` |
| lt | `OpenVoiceOS/parakeet-tdt-0.6b-v3-coreml-int8` |
| lv | `OpenVoiceOS/parakeet-tdt-0.6b-v3-coreml-int8` |
| mt | `OpenVoiceOS/parakeet-tdt-0.6b-v3-coreml-int8` |
| pl | `OpenVoiceOS/parakeet-tdt-0.6b-polish-coreml-int8` |
| ro | `OpenVoiceOS/parakeet-tdt-0.6b-v3-coreml-int8` |
| ru | `OpenVoiceOS/parakeet-tdt-0.6b-v3-coreml-int8` |
| sk | `OpenVoiceOS/parakeet-tdt-0.6b-v3-coreml-int8` |
| sl | `OpenVoiceOS/parakeet-tdt-0.6b-slovenian-coreml-int8` |
| sv | `OpenVoiceOS/parakeet-tdt-0.6b-v3-coreml-int8` |
| uk | `OpenVoiceOS/parakeet-tdt-0.6b-v3-coreml-int8` |
| vi | `OpenVoiceOS/parakeet-ctc-0.6b-vi-coreml-int8` |

The plugin sends no language code to the model. This also applies to the multilingual `v3` model.

## Other models and variants

`_ALL_REPOS` in `ovos_stt_plugin_coreml/__init__.py` lists model repositories for each language.
Print the list from the root of the clone:

```bash
sed -n '/^_ALL_REPOS/,/^}/p' ovos_stt_plugin_coreml/__init__.py
```

The plugin does not check `repo_id` against this list.
It accepts a repository that has the layout of a [model directory](configuration.md#model-directory).

The end of a repository name tells you the weight format. Not every model has every variant.

| Name ends with | Weights |
|---|---|
| `-coreml` | the FLOAT32 export |
| `-fp16` | 16-bit float |
| `-int8` | 8-bit linear quantization |
| `-4bit` | 4-bit palette |
| `-6bit` | 6-bit palette |

The conversion script uses FLOAT32 compute precision by default.
Its help text says that FP16 compute gives NaN output with real audio for the 0.6b conformer models.

The OpenVoiceOS organization has a [collection of CoreML models](https://huggingface.co/collections/OpenVoiceOS/stt-asr-coreml-69a0fa2e3ccaf5a7690de254) on Hugging Face.

## Sources of the models

| Models | Source |
|---|---|
| `parakeet-*` | NVIDIA Parakeet, and fine-tuned versions of it |
| Dutch, Estonian, Polish, Portuguese and Slovenian `parakeet-tdt-0.6b-*` | fine-tuned by [yuriyvnv](https://huggingface.co/yuriyvnv) |
| `parakeet-rnnt-1.1b-es` | `parakeet-rnnt-1.1b`, fine-tuned on Spanish Common Voice 17 |
| `stt-eu-conformer-transducer-large-v2` | HiTZ |
| `stt-ca-es-conformer-transducer-large` | Projecte Aina |
| `stt-los-conformer-transducer-large` | BSC-LT (Catalan, Spanish, Galician and Basque) |

---
[Home](index.md) · [Next →](configuration.md)
