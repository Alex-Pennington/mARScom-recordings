# mARScom recordings

[**Watch the T6 recording online**](https://alex-pennington.github.io/mARScom-recordings/) · [Embed on marscom.app](EMBED.md) · [Try the iframe](https://alex-pennington.github.io/mARScom-recordings/embed.html)

Select a chapter or search the screen and audio cues. **Next audio cue** skips quiet checks. **Share** provides a link or iframe that can start at a specific chapter.

## T6 · Software-only sequence

[**Full recording · 38:52**](https://github.com/Alex-Pennington/mARScom-recordings/raw/refs/heads/main/output/phase-D/T6-software.mp4) · [22 individual videos and start times](output/phase-D/) · [Storyboard PDF](output/phase-D/T6-storyboard.pdf) · [Offline player](output/phase-D/T6-review.html)

[![Robust link setup with the two station kiosks and station A’s receive waveform](output/phase-D/T6-cover.jpg)](https://github.com/Alex-Pennington/mARScom-recordings/raw/refs/heads/main/output/phase-D/T6-software.mp4)

The film follows the 22 entries in the candidate 9 choice 6 menu. The software stations use simulated radios. Labeled offline checks cover steps that require equipment or data unavailable on the stand. The recording keeps the kiosk screens and key overlays visible for reading. The 48 kHz stereo track carries station A’s received modem signal on the left and station B’s on the right.

[**Chapter 13 · Digital voice**](https://alex-pennington.github.io/mARScom-recordings/?chapter=13) plays the original voice, the modem signal and the decoded Codec2 voice from A to B, then B to A. Both voice clips play in the center. Open **Audio** to jump to any of the six cues.

**Test results** include acknowledgment timeouts in chapter 8, a robust-link timeout followed by a successful retry in chapter 11, a missed group reply in chapter 18 and a manual release failure in chapter 21. [Review the exceptions](output/phase-D/#test-exceptions-and-retries) · [Inspect the individual checks](output/phase-D/test-results.json) · [Read the capture method](production/)

For offline navigation, save `T6-review.html` and `T6-software.mp4` in the same folder. Open the HTML file to jump to a chapter, shot or audio cue.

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
