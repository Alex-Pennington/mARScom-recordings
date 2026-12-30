# Phase D production notes

This is a filmed software walkthrough of the 22 entries under `choice6` in the candidate 9 station's `tools/harness_targets.json`. [Chapter index and downloads](../output/phase-D/)

## How to read the film

The stations are local processes with synthetic identities. The same appliance core, browser interface, controller and software modems as the [pilot](../pilot/README.md) run against the project's simulated radio equipment. A is the keyed station, and B is the radio head. The on-screen clock belongs to the test system. Separate takes, including retakes, are edited into menu order. A new test may start from a fresh pair. The progress bar and shot numbers restart with each chapter.

The film holds short prompts, combines repeated navigation keys and shortens idle waits. A key badge shows the captured input for a shot. Text can arrive as typed characters or in one insertion. In particular, inserting the long ARQ test body in one operation lets the rest of the browser test proceed within the live link timeout. The harness still checks the full payload. The screen times in the edit cannot be used to judge protocol timing.

The modem waveform shows a 20 ms window on the indicated receiver. The source tracks are the two native 48 kHz L16 RTP streams on the simulated air path. We retain sample spacing during each burst, pad the editorial holds with silence and apply the pilot's 9 dB listening reduction at AAC encoding. There is no microphone or desktop mix.

Digital voice uses a 2.3-second synthetic speech clip generated with FFmpeg's flite filter and encoded by the station’s Codec2 700C path. For each direction, Chapter 13 plays the source WAV, the original received modem burst, then the PCM returned by the receiving station’s playback check. Both receivers returned 18,240 samples matching the reference decode. The edit resamples the 8 kHz speech to 48 kHz with SciPy and centers it. The modem signal stays on the receiving side. No separately licensed MELPe library was installed.

## Coverage

| Menu entries | Filmed evidence and limits |
|---|---|
| 01–06 | Fresh local starts, service-table validation, simulated station setup, identities, live receiver counts and the FT-897D front-end case. The scanner cleanup and fresh-install decisions use upstream fixtures. The stand uses user-owned test tables and the core's documented test flag. These are local readiness checks. Neither physical station was accessed or reinstalled. |
| 07–08 | The two-way kiosk message and receipt case, then the reply-window case with a lost-link check, a local send, a forced data-frame loss and ARQ delivery. |
| 09–12 | Standing grants, emission control, robust link setup and the AQC and follow-on channel cases on the controller stand. |
| 13–16 | Bidirectional Codec2, changing and restoring the services in Settings, scanner-plan and word-label fixtures, and the self-receive payload test. The five decoded modes were 600S, 75S, 75L, 1200S and 4800S. |
| 17–20 | The actual controller's TX read on the simulated radio, collective calls, controller-authority tests and simulated bench interlocks. The project's fake FT-897D lacks a BD reply. For the TX read alone, the simulated peripheral supplies the recorded receive byte FF from the project's test case. The controller and its judge are unchanged. |
| 21–22 | Polls and channel selection on the stand. The stand has no physical scanner or installed scanner LQA database. The per-service check runs the project's fixture against an LQA database built from service-tagged word rows. The final kiosk readback shows the software stations after cleanup. |

The offline cards summarize assertions from the named passing test suites. A passing negative test means the software correctly detected a simulated problem. Physical RF, antenna and dummy-load performance, scanner hardware, WWV holds, deployment and service-manager isolation are outside the software evidence.

## Reproduce the workflow

Use a Linux x86-64 host with the [pilot dependencies and source access](../pilot/README.md), Chromium, SciPy, FFmpeg with flite and libx264, DejaVu and Open Sans fonts, dpkg-deb and libcodec2 1.2. The helper can extract Debian's matching Codec2 command-line package locally. Start at the repository root. Build and capture need local multicast and loopback ports. Use a dedicated work directory. The runner creates temporary fixture directories, uses no physical device and does not invoke the hardware menu.

```bash
bash pilot/build.sh
bash production/build.sh
source pilot/env.sh
export ROOT
python -IB production/fixtures.py
bash production/run.sh preflight:setup roundtrip windows standing:grant emcon radio follow:traffic
bash production/run.sh voice:speech scan payload tx:status collective:group lqa:quality
```

The published edit used two takes of chapter 8. The B-to-A direction came from `ONE_WAY=B bash production/run.sh windows:reply`, followed by the completed A-to-B section of `windows`. A clean two-way run needs only `windows`. For chapter 11 the runner attempts both independent directions even if the first one fails. The first pair completed the call from B to A. A's return call exceeded the response window. The same A-to-B case ran on a fresh pair using `ONE_WAY=A bash production/run.sh radio:return`. The edit retains both the timeout and the complete retry. In chapter 12 the initial AQC checks run through the controllers before the browser walkthrough starts. The caption “Controller audio / Kiosk reference” identifies the later screen used for context during that opening audio. Chapter 22 uses the final station readback from an earlier LQA run named `lqa`. On a fresh run the editor uses the readback from `quality` if no earlier run is present.

The argument after a colon names a new take directory. Existing takes are never overwritten. The pair lock prevents port reuse on the same lane. Controller checks are sensitive to host load. Inspect each log under `logs/` and each take's `result.json` before editing. Retake any incomplete sections and choose the appropriate names in `scenes.py`. The script exits for a failed take and the batch continues to the next independent case. A repeat may have a different outcome or different screen timing. Review the captions against the fresh evidence. The original pilot and its self-contained capture kit remain unchanged.

```bash
PROOF=1 bash production/render.sh {1..22}
python production/story.py --proof
bash production/render.sh 1 2 3 4 5 6 7 13 14 15 16 19 20
CRF=25 bash production/render.sh 10 17 22
CRF=27 bash production/render.sh 8 18 21
CRF=28 bash production/render.sh 12
CRF=29 bash production/render.sh 9 11
python production/verify.py {1..22}
python production/story.py
python production/evidence.py
python production/assemble.py
python production/player.py
python production/review.py
python player/cues.py
(cd output/phase-D && sha256sum -c SHA256SUMS)
```

The edit lists, full-resolution proof frames, raw browser events, link captures and lossless PCM stay under the working directory's ignored `production/edits` and `production/takes`. The published MP4s, verification files, storyboard and production scripts are the distribution set. The chapter checks decode each movie and measure each audible interval against its source. The assembly script joins the video streams and encodes the continuous PCM timeline once. If the total would exceed GitHub’s 100 MiB single-file limit, `bash production/compact.sh` produces a smaller encode of chapter 8 from the original frames. Use `COMPACT=1 python production/assemble.py` in that case. The playback report records whether the master uses this alternative.
