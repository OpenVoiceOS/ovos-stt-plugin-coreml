# OVOS CoreML STT plugin

<!-- agent-hint
covers: what the plugin does, install, configuration keys, one Python example, links to docs/
source: ovos_stt_plugin_coreml/__init__.py, setup.py, requirements.txt
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) speech-to-text plugin runs speech recognition models with Apple CoreML.
It runs CTC, RNN-T and TDT models that are exported to CoreML.
It transcribes on the device and sends no audio over the network.
It has a default model for 30 language codes.

## Install

The plugin is not on PyPI. Install it from the source:

```bash
git clone https://github.com/OpenVoiceOS/ovos-stt-plugin-coreml
cd ovos-stt-plugin-coreml
uv pip install . "coremltools>=7.1" numpy huggingface-hub
```

- Run these commands in the environment that runs OpenVoiceOS.
- The plugin needs macOS to run a model.
- Name `coremltools` and `numpy` in the command. The package metadata does not declare them.
- `huggingface-hub` is necessary when the plugin downloads a model.
- Use a Python version for which [coremltools](https://pypi.org/project/coremltools/#files) has a wheel.

These pages describe the `dev` branch, which is the default branch.
The `master` branch does not have all of these features.

For native CoreML loading, also install [PyObjC](docs/configuration.md#native-coreml-loading-with-pyobjc).

## Configuration

Put the plugin name in `mycroft.conf`, then restart OpenVoiceOS:

```json
{
  "stt": {
    "module": "ovos-stt-plugin-coreml",
    "ovos-stt-plugin-coreml": {
      "compute_units": "all"
    }
  }
}
```

With no `repo_id` and no `metadata` key, the plugin selects the [default model for the language](docs/models.md).
The plugin downloads that model from Hugging Face when it loads.

| Key | Default | Effect |
|---|---|---|
| `lang` | the OpenVoiceOS language | Selects the default model. |
| `repo_id` | none | The Hugging Face model repository to download. |
| `metadata` | none | The path of a local `metadata.json`. The plugin then ignores `repo_id`. |
| `model_type` | from the metadata | `ctc` or `tdt`. The plugin treats every other value as `ctc`. |
| `compute_units` | `all` | `all`, `cpu_only`, `cpu_and_gpu` or `cpu_and_ne`. |
| `vocab` | `vocab.json` next to `metadata.json` | The path of the token list. |
| `encoder` | from the metadata | The path of the mel encoder model. |
| `decoder` | from the metadata | The path of the CTC decoder, or of the TDT and RNN-T prediction network. |
| `joint_decision_single_step` | from the metadata | The path of the TDT and RNN-T joint model. |
| `max_symbols_per_step` | `10` | TDT and RNN-T: the maximum number of tokens at one frame position. |
| `lm` | none | CTC: the path of an ARPA language model. It turns on beam search. |
| `lm_weight` | `0.3` | CTC with `lm`: the multiplier of the language model score. |
| `word_bonus` | `1.0` | CTC with `lm`: the score that each word adds. |
| `beam_width` | `100` | CTC with `lm`: the number of hypotheses that the search keeps. |

## Example

Run this code from the root of the clone:

```python
from ovos_plugin_manager.utils.audio import AudioFile
from ovos_stt_plugin_coreml import CoremlSTT

stt = CoremlSTT(config={"lang": "en-us"})

with AudioFile("scripts/test_audio/en.wav") as source:
    audio = source.read()

print(stt.execute(audio))
```

`execute` returns the transcript as a string.
The first run downloads the model.

## Documentation

| Page | What you get there |
|---|---|
| [Models](docs/models.md) | The default model for each language, the model variants and their sources. |
| [Configuration](docs/configuration.md) | Local models, the model directory, compute units and the language model. |
| [Decoding](docs/decoding.md) | How the plugin changes audio into text, and its limits. |
| [Model conversion](docs/conversion.md) | The scripts that export NVIDIA Parakeet models to CoreML. |
| [STT plugins in the OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/stt-plugins/) | How OpenVoiceOS uses STT plugins, and the other plugins. |

## Credits

The models come from [NVIDIA Parakeet and other research groups](docs/models.md#sources-of-the-models).
`scripts/download_test_audio.py` gets the test clips from Hugging Face datasets.
Japanese comes from `OpenSpeechHub/Common-Voice-17-Ja`.
Vietnamese comes from `tsdocode/common_voice_13_0_vi_pseudo_labelled`.
The other languages come from `FluidInference/fleurs`.
For the license of a clip, read its dataset card.

## License

Apache License 2.0. See [LICENSE](LICENSE).
This license covers the code. For the license of a model, read its model card.
