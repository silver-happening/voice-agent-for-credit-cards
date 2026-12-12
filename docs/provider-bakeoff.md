# Provider bake-off

Dhwani stays on the Sarvam defaults until a measured miss says otherwise.

Live defaults, unchanged by this check:

- Speech-to-text: Saaras v4, `codemix`, `hi-IN`, websocket `SarvamSTTService`
- Language model: `sarvam-105b-conversations`
- Voice: Bulbul v4 Flash, `simran_enhi_customer`
- Turn taking: Smart-Turn v3

## What is already known

Bulbul, through Pipecat 1.18, sends audio and does not send word timestamps. Barge-in still cuts the reply by sentence length. Saaras v4 on the REST API can return word timestamps. Those timestamps describe the recording. They do not tell the caller which word is being spoken, so they do not change barge-in.

The live Hinglish call already used Smart-Turn. End of turn and interruption both felt fine, so turn taking stays on Smart-Turn.

Deepgram Nova-3 and Cartesia are optional benchmarks. This run does not score them. That is not a reason to switch.

## How a score is produced

`make bakeoff` speaks each scripted line with Bulbul, then transcribes it with Saaras. There are 40 Hinglish lines and 20 English lines, including fees and numbers. It times the first audio byte for Simran, and times the first token plus a card tool call on 20 scripted turns.

That speech score is a synthetic round trip. It is not word error on a human voice. The exit bar is still 15% Hinglish word error and 95% number accuracy on human speech. A synthetic pass does not close that bar. A synthetic miss is a reason to listen again before changing speech-to-text. The command writes no score when `SARVAM_API_KEY` is missing.

The voice is `simran_enhi_customer`. That choice is locked. The bake-off saves one sample at `data/bakeoff/samples/simran_enhi_customer.wav`.

<!-- bakeoff:start -->

No Sarvam run is recorded yet. `make bakeoff` fills this table when
`SARVAM_API_KEY` is set in the terminal. Empty cells are not a pass.

| Check | Sample | Result | Bar |
| --- | --- | --- | --- |
| Hinglish word error, synthetic | 40 lines | not measured | 15% or lower |
| English word error, synthetic | 20 lines | not measured | informational |
| Number recall, synthetic | scripted digits | not measured | 95% or higher |
| Simran first audio | 3 | not measured | lower is better |
| Language-model time to first token | 20 turns | not measured | informational |
| Language-model tool card, exact | 20 turns | not measured | informational |
| Bulbul word timestamps in Pipecat | code | no | sentence timing stays |
| Deepgram Nova-3 multi | | not measured | left as a benchmark |
| Cartesia | | not measured | left as a benchmark |
| Smart-Turn on Hinglish | live call | caller said it felt fine | keep smart_turn |

<!-- bakeoff:end -->
