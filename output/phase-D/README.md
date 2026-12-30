# T6 · Software-only sequence

[**Full recording · 38:52**](https://github.com/Alex-Pennington/mARScom-recordings/raw/refs/heads/main/output/phase-D/T6-software.mp4) · [Storyboard](T6-storyboard.pdf) · [Chapter player](T6-review.html) · [Test results](test-results.json) · [Playback checks](verified.json) · [SHA-256](SHA256SUMS)

Download the full MP4 and `T6-review.html` into the same folder to browse the chapters, shots and audio cues offline. Open the HTML file in a recent browser. The standalone MP4 also contains chapter markers.

The two stations use synthetic call signs. Modem signals play at their original speed, with station A on the left and station B on the right. In chapter 13, the original and decoded voices play through both channels. Short screens and prompts stay up longer for reading.

The software stand uses simulated radios, local processes and test service tables. Chapters marked **Offline fixture** show results from the named automated checks. Hardware installation, physical scanner performance, RF output, antenna loads and WWV synchronization remain outside this run.

[Production method and test coverage](../../production/) · [Source menu](https://github.com/Alex-Pennington/mARScom/blob/d51d166178b2969479f7b0eb7e64824db623d527/tools/harness_targets.json#L376)

## Test exceptions and retries

- **08 · ALE reply windows** — Both messages and receipts arrived. When B called A, the controllers logged unexpected acknowledgment timeouts in both directions.
- **11 · Robust link setup** — Station A’s first call timed out. A new pair completed the return call and delivered the message and receipt. Both attempts are shown.
- **18 · Collective calls** — The group call received no response in the required slot. AnyCall and AllCall passed their silence checks.
- **21 · Link quality polling** — The call linked on the highest-ranked channel, QAF1. When the operator tried to release it, the station reported no active link. Cleanup passed.

## Recordings

| # | Chapter | Start | Length | What to watch for |
|---|---|---|---|---|
| 01 | [Pre-key checks](https://github.com/Alex-Pennington/mARScom-recordings/raw/refs/heads/main/output/phase-D/chapters/01-prekey.mp4) | 00:00 | 00:14 | Check both station cores and validate their service tables before sending. |
| 02 | [Scanner cleanup](https://github.com/Alex-Pennington/mARScom-recordings/raw/refs/heads/main/output/phase-D/chapters/02-scan-cleanup.mp4) | 00:14 | 00:10 | Recover the scan plan after an interrupted service test. |
| 03 | [Prepare station A](https://github.com/Alex-Pennington/mARScom-recordings/raw/refs/heads/main/output/phase-D/chapters/03-fresh-gangleri.mp4) | 00:24 | 00:15 | Start a fresh local station with a simulated FT-897D and a separate keying service. |
| 04 | [Prepare station B](https://github.com/Alex-Pennington/mARScom-recordings/raw/refs/heads/main/output/phase-D/chapters/04-fresh-har.mp4) | 00:39 | 00:06 | Start the second station with the simulated radio head and check its service address. |
| 05 | [Paired readiness](https://github.com/Alex-Pennington/mARScom-recordings/raw/refs/heads/main/output/phase-D/chapters/05-t2-both.mp4) | 00:45 | 00:14 | Read both call signs and verify that each modem is receiving packets. |
| 06 | [Radio front end](https://github.com/Alex-Pennington/mARScom-recordings/raw/refs/heads/main/output/phase-D/chapters/06-frontend.mp4) | 00:59 | 00:22 | Read the simulated radio, apply a correction and check the readback. |
| 07 | [Message and receipt](https://github.com/Alex-Pennington/mARScom-recordings/raw/refs/heads/main/output/phase-D/chapters/07-t3.mp4) | 01:21 | 01:59 | Send a message, return a station receipt and repeat in the opposite direction. |
| 08 | [ALE reply windows](https://github.com/Alex-Pennington/mARScom-recordings/raw/refs/heads/main/output/phase-D/chapters/08-ale.mp4) | 03:19 | 09:27 | Place an automatic link call, exchange data and check the return windows in both directions. |
| 09 | [Automatic receipt](https://github.com/Alex-Pennington/mARScom-recordings/raw/refs/heads/main/output/phase-D/chapters/09-standing.mp4) | 12:46 | 02:37 | Grant automatic receipts on the receiving station and exchange messages in both directions. |
| 10 | [Emission control](https://github.com/Alex-Pennington/mARScom-recordings/raw/refs/heads/main/output/phase-D/chapters/10-emcon.mp4) | 15:23 | 02:56 | Apply emission control and check which automatic actions the station can still take. |
| 11 | [Robust link setup](https://github.com/Alex-Pennington/mARScom-recordings/raw/refs/heads/main/output/phase-D/chapters/11-rlsu.mp4) | 18:19 | 06:07 | Use the 3G modem to establish the link and test delivery in both directions. |
| 12 | [Follow-on channels](https://github.com/Alex-Pennington/mARScom-recordings/raw/refs/heads/main/output/phase-D/chapters/12-follow-on.mp4) | 24:26 | 03:56 | Set up the link on the calling channel and move traffic to the assigned channel. |
| 13 | [Digital voice](https://github.com/Alex-Pennington/mARScom-recordings/raw/refs/heads/main/output/phase-D/chapters/13-voice.mp4) | 28:22 | 01:16 | Compare the original voice, the modem signal and the decoded Codec2 700C speech in both directions. |
| 14 | [Worked services](https://github.com/Alex-Pennington/mARScom-recordings/raw/refs/heads/main/output/phase-D/chapters/14-scan-services.mp4) | 29:38 | 01:16 | Change the services in Settings, check the new list and restore the original selection. |
| 15 | [Channel labels](https://github.com/Alex-Pennington/mARScom-recordings/raw/refs/heads/main/output/phase-D/chapters/15-word-label.mp4) | 30:54 | 00:10 | Check how the scanner and controller record the channel of each received ALE word. |
| 16 | [Payload modes](https://github.com/Alex-Pennington/mARScom-recordings/raw/refs/heads/main/output/phase-D/chapters/16-payload-modes.mp4) | 31:04 | 01:31 | Use station A’s own receiver to check each configured numeric mode in Compose. |
| 17 | [Transmit status](https://github.com/Alex-Pennington/mARScom-recordings/raw/refs/heads/main/output/phase-D/chapters/17-tx-read.mp4) | 32:34 | 00:20 | Read the radio status while the simulated station is in receive mode. |
| 18 | [Collective calls](https://github.com/Alex-Pennington/mARScom-recordings/raw/refs/heads/main/output/phase-D/chapters/18-collective.mp4) | 32:54 | 01:44 | Compare a group call, an AnyCall and a receive-only AllCall. |
| 19 | [Controller authority](https://github.com/Alex-Pennington/mARScom-recordings/raw/refs/heads/main/output/phase-D/chapters/19-key-order.mp4) | 34:38 | 00:20 | Check which requests the keying service accepts from a station controller. |
| 20 | [Transmit interlocks](https://github.com/Alex-Pennington/mARScom-recordings/raw/refs/heads/main/output/phase-D/chapters/20-air-steps.mp4) | 34:58 | 00:20 | Run the bench, push-to-talk and first transmission checks on a simulated station. |
| 21 | [Link quality polling](https://github.com/Alex-Pennington/mARScom-recordings/raw/refs/heads/main/output/phase-D/chapters/21-lqa-poll.mp4) | 35:18 | 03:05 | Compare channel quality, add noise and check the channel selected for a call. |
| 22 | [Link quality by service](https://github.com/Alex-Pennington/mARScom-recordings/raw/refs/heads/main/output/phase-D/chapters/22-lqa-service.mp4) | 38:23 | 00:29 | Check that a station heard on one service is scored under that service alone. |
