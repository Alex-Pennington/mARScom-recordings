# mARScom T1   /   Message and receipt

The 58.9 second pilot shows the first leg of the T1 controller stand. Station A sends a message to B. B opens it, inspects the reception details and returns a station receipt. A then opens the original message and checks the receipt. The 20 shots show screens from one run. The two stations used synthetic identities, a local simulated radio link and the production Web build. No radiated transmission or hardware deployment took place.

## Review

Open T1-preview.mp4 with sound or use T1-review.html in a browser to jump to a shot. The PDF contains the shot order, key cues and time ranges. The video has no narration. At 00:20.44 the message is audible on the right, and at 00:48.54 the receipt is audible on the left.

The UI includes notices about absent physical scanner and receive directories. The T1 stand decodes over its own live 110A path. The optional content re-encoding check is unavailable on this host. The receiver reports a passing checksum, and the sender shows the matching station receipt. Voice and physical station tests are outside this pilot.

## Inputs and test boundary

- [Suite index d51d166](https://github.com/Alex-Pennington/mARScom/tree/d51d166178b2969479f7b0eb7e64824db623d527) pins candidate 9. The assembled station commit starts with 3ddb525 and the core with 422968e. The exact receipt and all nine child pins are in evidence/.
- The [Phase 8 runner](https://github.com/Alex-Pennington/mARScom-audit/blob/fc4df77450916a560d2ced41d6d3c07b438150d9/phase8/stand.py) runs the assembled T1 pair in private process groups using test fixtures for systemd membership. This exercises both controllers and both modems. It does not validate systemd isolation, physical keying, an RF path, the complete T1 tier or T6.
- The Playwright test sets up the address books. It performs send and receipt using the screens, checks the return against the original ID and repeats with roles reversed. A separate browser check verifies a standing grant and its revocation. Both cases passed on two fresh starts. The second direction and grant check are outside the edit.
- The observer runs in a separate copy of the test driver. It takes a PNG before a key or text entry, records trusted keydown events, and uses Chromium screencast frames for the intervening motion. Capture takes some time. These runs measure functional results only.
- The station project's read-only RTP tap listens to both multicast groups on this host with sender TTL 0. Each stream carries 48 kHz mono L16. The packet sequences were continuous during both captures. A.wav is A's receive channel and B.wav is B's. The station audio and browser timestamps use the same machine clock.
- The edit slows visible typing and holds brief screens, including the message tabs. It preserves each burst at real speed, with quiet lead-in and tail. Editorial pauses outside these windows are silent. T1-link.wav contains the original samples for the two windows in the edit. The video uses AAC at 9 dB below that WAV to make modem tones easier to listen to. The waveform shows 20 ms of the receiving channel per frame.
- The first run and the new run share the same procedure. Message subjects, timestamps and event timing will differ. The edit validates the expected keystrokes, receipt, burst durations and screen order before use. Review fresh captures for visual differences.

## Render the included take

Work from the folder containing pilot/ and takes/ after extracting the kit. The recording, timing information and browser pictures are sufficient to render the pilot without building any of the appliance repositories. The archive includes both original RTP streams and WAVs for the first run. The second run's summary is in evidence/.

The renderer uses Linux, Python 3.12, NumPy, ReportLab, pypdf, Node 24, npm and FFmpeg with libx264 and AAC. The layout uses Open Sans and DejaVu Sans Mono from /usr/share/fonts/truetype. The HTML file embeds its video. A managed browser may restrict local HTML playback, in which case the MP4 and PDF work independently.

```sh
python3 -m venv --system-site-packages venv
source pilot/env.sh
python -m pip install -r pilot/requirements.txt
(cd pilot && npm ci --no-fund --no-audit)
bash pilot/render.sh check rebuilt
python pilot/review.py rebuilt
python pilot/verify.py rebuilt
```

The render writes to the output directory supplied on the command line. The JSON edit list records source frames and edit times. Verification decodes the video, compares every shot to its reference frame, checks the PDF and measures the two playback channels against the original samples. It writes verified.json.

## Capture another software run

For a fresh build, use a Linux host with Git, CMake, g++, make, the SQLite, OpenSSL, zlib and Expat development files, curl, unzip and Chromium at /usr/bin/chromium. This setup was tested on Debian 13 x86-64. The build script includes the header fallback for the system SQLite library on that platform. It needs source and package network access. The simulated stations need local multicast loopback, pseudo-terminals, Unix sockets and the T1 stand ports available. Run one pair at a time. Use a new take name each time.

```sh
bash pilot/build.sh
source pilot/env.sh
python -IBu pilot/record.py next
bash pilot/render.sh next next-output
python pilot/review.py next-output
python pilot/verify.py next-output
```

On the original Cloud host the build and renderer dependencies are already present. Start at the source command above. All capture data stays outside the assembled station and core trees. Keep recordings out of source control.
