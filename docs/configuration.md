# Configuration

<!-- agent-hint
covers: model selection, local model directory, metadata keys, compute units, PyObjC loading, language model
source: ovos_stt_plugin_coreml/__init__.py, ovos_stt_plugin_coreml/lm.py
generated: no
verify: python3 docs/check_examples.py
see: ../README.md, decoding.md
-->

This page shows how to select a model and set the runtime options.
The [README](../README.md#configuration) lists all the keys and their defaults.

## How the plugin finds a model

```mermaid
flowchart TD
    A{metadata set?} -- yes --> D[Read that metadata.json]
    A -- no --> B{repo_id set?}
    B -- yes --> C[Download the repository]
    B -- no --> E[Select the default repository for the language]
    E --> C
    C --> D
```

## A model from Hugging Face

```json
{
  "stt": {
    "module": "ovos-stt-plugin-coreml",
    "ovos-stt-plugin-coreml": {
      "repo_id": "OpenVoiceOS/parakeet-tdt-1.1b-coreml-int8"
    }
  }
}
```

The plugin downloads the full repository with `snapshot_download` from `huggingface_hub`.
The files go into the Hugging Face cache. Set `HF_HOME` to move the cache.
Without `huggingface_hub`, the plugin raises `ImportError`.

## A local model

```json
{
  "stt": {
    "module": "ovos-stt-plugin-coreml",
    "ovos-stt-plugin-coreml": {
      "metadata": "/path/to/model/metadata.json"
    }
  }
}
```

### Model directory

A model directory holds `metadata.json`, `vocab.json` and the `.mlpackage` models.
The `components` object in `metadata.json` names each model. The plugin reads these component names:

- `mel_encoder`: all model types.
- `ctc_decoder`: CTC models.
- `decoder` and `joint_decision_single_step`: TDT and RNN-T models.

The plugin reads these metadata keys:

| Metadata key | Necessary | Use |
|---|---|---|
| `sample_rate` | yes | The plugin changes the audio to this rate. |
| `max_audio_samples` | yes | The length of the audio window, in samples. |
| `components` | TDT and RNN-T: yes. CTC: yes, unless the configuration gives all paths | `components.<name>.path` gives the file of each model. |
| `blank_id` | no | The blank token. The default is `vocab_size`. |
| `vocab_size` | no | The fallback for `blank_id`. The default is `1024`. |
| `duration_bins` | no | TDT: the list that changes a duration index into a frame count. |

For TDT and RNN-T models, `components.decoder.inputs` must give the shapes `h_in` and `c_in`.

### Model paths

Set a path key when a model is not at the place that the metadata names.

```json
{
  "stt": {
    "module": "ovos-stt-plugin-coreml",
    "ovos-stt-plugin-coreml": {
      "metadata": "/path/to/model/metadata.json",
      "vocab": "/path/to/model/vocab.json",
      "encoder": "/path/to/model/parakeet_mel_encoder.mlpackage",
      "decoder": "/path/to/model/parakeet_decoder.mlpackage",
      "joint_decision_single_step": "/path/to/model/parakeet_joint_decision_single_step.mlpackage"
    }
  }
}
```

A path from the metadata is relative to the directory of `metadata.json`.
A path from the configuration is used as you write it. Use an absolute path.
The plugin still reads `metadata.json` for the audio values and the LSTM state shapes.
That file comes from `metadata`, from `repo_id` or from the default model.

## Compute units

```json
{
  "stt": {
    "module": "ovos-stt-plugin-coreml",
    "ovos-stt-plugin-coreml": {
      "compute_units": "cpu_only"
    }
  }
}
```

The value is not case sensitive, and `-` is the same as `_`.
An unknown value raises `ValueError`.
The TDT and RNN-T prediction network always runs on the CPU.

## Native CoreML loading with PyObjC

```bash
uv pip install pyobjc-framework-CoreML pyobjc-framework-Cocoa
```

With PyObjC, the plugin compiles each `.mlpackage` to `.mlmodelc` and loads it with the CoreML framework.
Without PyObjC, `coremltools` loads the `.mlpackage`.

The plugin writes next to each `.mlpackage`, so the model directory must be writable:

- `<name>.mlmodelc`: the compiled model, with PyObjC only.
- `<name>.deref.mlpackage`: a full copy, when the package holds symbolic links. The Hugging Face cache uses such links.

The plugin uses these files again, and makes them again when the package is newer.

## Language model for CTC

An ARPA language model turns on beam search. Only the CTC decoder uses it.

```json
{
  "stt": {
    "module": "ovos-stt-plugin-coreml",
    "ovos-stt-plugin-coreml": {
      "metadata": "/path/to/model/metadata.json",
      "model_type": "ctc",
      "lm": "/path/to/language_model.arpa"
    }
  }
}
```

A model that has a TDT decoder and a CTC decoder uses the TDT decoder.
Set `model_type` to `ctc` to use the CTC decoder and the language model.

The ARPA file must obey these rules:

- It is plain text. Decompress a `.gz` file first.
- A tab separates the fields of each line. In a 2-gram line, a tab must also separate the two words. KenLM writes a space there: change that space to a tab. If you do not, the plugin gives no error and uses only the 1-grams.
- The plugin reads the 1-grams and the 2-grams, and ignores longer n-grams.
- The words must match the model output, with the same letter case.

---
[← Prev](models.md) · [Home](index.md) · [Next →](decoding.md)
