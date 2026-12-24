# Decoding

<!-- agent-hint
covers: audio window, decoder selection, CTC greedy and beam search, TDT and RNN-T loop, result format
source: ovos_stt_plugin_coreml/__init__.py, ovos_stt_plugin_coreml/lm.py
generated: no
verify: python3 docs/check_examples.py
see: configuration.md
-->

This page shows what the plugin does with the audio, and the limits of the result.

```mermaid
flowchart LR
    A[Audio] --> B[mel_encoder]
    B --> C{model type}
    C -- ctc --> D[ctc_decoder]
    D --> E[greedy or beam search]
    C -- tdt --> F[decoder and joint loop]
    E --> G[Text]
    F --> G
```

## Audio input

The plugin changes the audio to the `sample_rate` of the model, as 32-bit floats.
The model has a fixed window of `max_audio_samples` samples.
The plugin adds zeros to shorter audio.
It removes the part of longer audio that does not fit, and gives no warning.

The conversion script makes a window of 15 seconds by default.
The plugin has no streaming mode.

## Decoder selection

The plugin selects the decoder with the first rule that applies:

1. `model_type` in the configuration. `tdt` selects the TDT loop, and every other value selects CTC.
2. `joint_decision_single_step` in the metadata `components` selects the TDT loop.
3. If not, the plugin selects CTC.

## CTC greedy

The plugin keeps only the encoder frames of the real audio, without the padding.
It takes the most probable token of each frame.
It removes repeated tokens and blank tokens.
The `▁` mark in a token becomes a space.

## CTC beam search

The plugin uses beam search when `lm` is set.

1. At each frame, it extends each hypothesis with the blank and with the 40 most probable other tokens.
2. A token that starts with `▁` ends a word. The plugin then scores that word with the bigram language model.
3. The word score is `lm_weight` times the log probability in nats, plus `word_bonus`.
4. It keeps the `beam_width` best hypotheses.
5. At the end, it scores the last word and returns the best hypothesis.

When the language model has no bigram for a word pair, the plugin uses the unigram value of the word.
It adds the backoff weight of the previous word.
A word that the model does not have gets a unigram value of -23.026.

## TDT and RNN-T

The encoder runs once for the full window. The plugin then moves through the encoder frames.

1. It runs the prediction network with the last token and the LSTM state.
2. It keeps the new state. This also occurs after a blank.
3. The joint model gets one encoder frame and the prediction. It returns a token and a duration index.
4. A blank moves the position forward by the duration, and by one frame at minimum.
5. A token with a duration of more than zero moves the position forward by that duration.
6. A token with a duration of zero keeps the position. The plugin runs the prediction network again.

After `max_symbols_per_step` tokens at one position, the plugin moves forward and drops the next token.
A pure RNN-T model from the conversion script always returns a duration of zero.

## Result

`transcribe` returns a list with one pair: the text and a confidence of `1.0`.
The plugin computes no confidence value.
`execute` returns the text only.

The `lang` argument of `transcribe` and the `language` argument of `execute` have no effect.
The plugin selects the model when it loads.

---
[← Prev](configuration.md) · [Home](index.md) · [Next →](conversion.md)
