# mARScom recordings

## T6 · Software-only sequence

[**Watch the Phase D chapters**](output/phase-D/) in choice 6 order. Each file uses the pilot’s 1080p layout. The recording combines local appliance runs with labeled offline fixtures for equipment-specific checks.

## T1 · Message and receipt

[**Play or download the 59-second pilot**](https://github.com/Alex-Pennington/mARScom-recordings/raw/refs/heads/main/output/T1-preview.mp4) · [Storyboard PDF](output/T1-storyboard.pdf) · [Download the interactive player](https://github.com/Alex-Pennington/mARScom-recordings/raw/refs/heads/main/output/T1-review.html)

[![Two mARScom stations exchanging a message, with Station B’s receive waveform](output/proof/09.png)](https://github.com/Alex-Pennington/mARScom-recordings/raw/refs/heads/main/output/T1-preview.mp4)

Station A sends a message, Station B reads it and returns a receipt, and Station A checks the receipt against the original message. The pilot shows the actual web screens and keystrokes. Brief screens stay visible longer so you can read them. The modem bursts play at their original speed.

| Video time | What to listen for | Stereo channel |
|---|---|---|
| 00:20.44 | Message from A to B | Right · B receives |
| 00:48.54 | Receipt from B to A | Left · A receives |

The rest of the video is quiet. The audio comes directly from the simulated link at 48 kHz. To jump to any of the 20 shots, download the HTML player and open it in a browser. The video is embedded in the file.

### Files

| File | Contents |
|---|---|
| [MP4](output/T1-preview.mp4) | 1920 × 1080 at 30 fps, 58.9 seconds, stereo |
| [Storyboard](output/T1-storyboard.pdf) · [Frames](output/proof/) | Twenty timed shots with keyboard cues |
| [Lossless stereo WAV](output/T1-link.wav) | Original receive samples for both transmissions on the video timeline |
| [Capture kit](https://github.com/Alex-Pennington/mARScom-recordings/raw/refs/heads/main/output/T1-capture-kit.zip) | Original screenshots, browser events, RTP streams, separate WAV masters, scripts and test records |
| [Production scripts](pilot/) · [Reproduction guide](pilot/README.md) | Build the stations, record a fresh test or render the included take |
| [Edit list](output/edit.json) · [Playback verification](output/verified.json) · [Checksums](SHA256SUMS) | Shot timing, decoded audio checks and file integrity |

### Test scope

The pilot uses the software-only T1 controller stand from [mARScom candidate 9](https://github.com/Alex-Pennington/mARScom/tree/d51d166178b2969479f7b0eb7e64824db623d527). Both stations used synthetic identities and a host-local simulated radio link. The [first run](evidence/check/summary.json) and [repeat](evidence/repeat/summary.json) both passed the bidirectional exchange and standing grant checks. The video follows the first exchange of the first run. Physical T6 testing is outside this recording.

To reproduce the edit from a clone, extract the capture kit’s `takes/` folder at the repository root and follow the [render instructions](pilot/README.md#render-the-included-take). Run `sha256sum -c SHA256SUMS` at the repository root to check the published files.
