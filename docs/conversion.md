# Model conversion

<!-- agent-hint
covers: script dependencies, conversion and quantization options, output files, other scripts
source: scripts/
generated: no
verify: python3 docs/check_examples.py
see: configuration.md, models.md
-->

This page shows how to export an NVIDIA Parakeet model to CoreML for the plugin.

## Install the script dependencies

The scripts are not part of the installed package. Run these commands from the root of the clone:

```bash
uv venv .venv-convert
source .venv-convert/bin/activate
uv pip install "coremltools>=8.0" numpy soundfile typer huggingface-hub torch "nemo_toolkit[asr]"
```

## Convert a model

```bash
python scripts/convert_nvidia_parakeet.py \
  --model-id nvidia/parakeet-tdt-0.6b-v2 \
  --output-dir ./parakeet-tdt-0.6b-v2-coreml
```

For a local `.nemo` file, add `--nemo-path`:

```bash
python scripts/convert_nvidia_parakeet.py \
  --model-id yuriyvnv/parakeet-tdt-0.6b-polish \
  --nemo-path /path/to/model.nemo \
  --output-dir ./parakeet-tdt-0.6b-polish-coreml
```

The script reads the model class from the name in `--model-id`:

- `tdt_ctc` or `tdt-ctc`: a hybrid model. The script exports the CTC decoder and the TDT parts.
- `ctc` without `tdt` or `rnnt`: a CTC model.
- every other name: a TDT or RNN-T model.

Set `--model-class` when the name does not tell the class.

| Option | Default | Effect |
|---|---|---|
| `--model-id` | `nvidia/parakeet-tdt_ctc-110m` | The model name. |
| `--nemo-path` | none | A local `.nemo` checkpoint. |
| `--model-class` | from the name | The NeMo model class. |
| `--output-dir` | `parakeet_coreml` | The model directory to write. |
| `--trace-audio` | `yc_first_minute_16k_15s.wav` in `scripts/` | The audio that traces the model. It must have the sample rate of the model. |
| `--max-audio-seconds` | `15.0` | The length of the audio window. |
| `--mel-encoder-cu` | `ALL` | Compute units of the mel encoder. |
| `--joint-cu` | `ALL` | Compute units of the joint model. |
| `--ctc-cu` | `ALL` | Compute units of the CTC decoder. |
| `--compute-precision` | `FLOAT32` | `FLOAT32` or `FLOAT16`. |
| `--ctc-only` | off | Hybrid model: export the CTC decoder only. |
| `--language` | empty | A language code for `metadata.json`. The plugin does not read it. |

These three options do not set where the model runs in the plugin: `--mel-encoder-cu`, `--joint-cu` and `--ctc-cu`.
When the plugin loads a model, it uses its own [`compute_units`](configuration.md#compute-units) key.
The TDT and RNN-T prediction network always runs on the CPU.

The conversion script sets the CoreML minimum deployment target to iOS 17.

## Output

The output directory holds `metadata.json`, `vocab.json` and these models:

| File | Model types |
|---|---|
| `parakeet_mel_encoder.mlpackage` | all |
| `parakeet_ctc_decoder.mlpackage` | CTC and hybrid |
| `parakeet_decoder.mlpackage` | TDT, RNN-T and hybrid |
| `parakeet_joint_decision_single_step.mlpackage` | TDT, RNN-T and hybrid |

## Compress the weights

```bash
python scripts/quantize_nvidia_parakeet.py \
  --input-dir ./parakeet-tdt-0.6b-v2-coreml \
  --output-dir ./parakeet-tdt-0.6b-v2-coreml-int8 \
  --dtype int8
```

| Option | Default | Effect |
|---|---|---|
| `--input-dir` | necessary | The model directory from the conversion. |
| `--output-dir` | necessary | A different directory for the result. |
| `--dtype` | `int8` | `int8`, `4bit` or `6bit`. The script also accepts `float16`, but then stops with a `RuntimeError`. `coremltools` has no `OpFp16Config` class. |

## Other scripts

| Script | What it does |
|---|---|
| `download_test_audio.py` | Downloads one test clip for each of nine languages into `scripts/test_audio/`. It skips a clip that exists, and the repository holds all nine. Add `--overwrite` to download them again. |
| `spot_check_parakeet.py` | Transcribes with each model directory in `--repos-root` whose name matches `--pattern` (default `parakeet-*-coreml*`). The default of `--repos-root` is a fixed path on one computer, so set it. It has its own decoder. |
| `validate_hf_models.sh` | Downloads published models and transcribes with the plugin. It needs the `huggingface-cli` command. A `huggingface-hub` release that installs only the `hf` command does not have it. |
| `spot_check_ctc.py` | Transcribes with the CTC model that `convert_to_coreml.py` writes. The current directory must hold `parakeet_ctc_coreml/`, `vocab.json` and `yc_first_minute_16k_15s.wav`. The script prints a space between all characters of the text. |
| `compile_modelc.py` | Compiles the models in `parakeet_ctc_coreml/` and `parakeet_ctc_coreml_quantized/` next to the script. It uses `xcrun coremlcompiler`. |
| `benchmark_rtf_tdt.py` | Measures the time of the TDT models. The code has a fixed input directory on one computer, so edit `base_dir` first. |
| `convert_to_coreml.py` | An older converter for `parakeet-tdt_ctc-110m`: mel encoder and CTC decoder. Set `--audio-path` to `scripts/yc_first_minute_16k_15s.wav`, because the default path is not in the repository. |
| `quantize_coreml.py` | Compresses the models in `parakeet_ctc_coreml/`. |
| `convert_to_coreml_tdt.py` | An older converter for `parakeet-tdt-0.6b-v3`. It does not run: the file has an indentation error. |
| `quantize_coreml_tdt.py` | Compresses the TDT models in `../parakeet_export/parakeet_coreml`. |
| `export_vocab.py` | Writes `vocab.json` from `./parakeet-tdt-ctc.nemo`. |
| `export_vocab_tdt.py` | Writes `vocab.json` and `model_info.json` from `./parakeet-tdt-0.6b-v3.nemo`. |

---
[← Prev](decoding.md) · [Home](index.md)
