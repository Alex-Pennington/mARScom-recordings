# Embed the mARScom T6 player

[Open the player](https://alex-pennington.github.io/mARScom-recordings/) · [Preview chapter 11](https://alex-pennington.github.io/mARScom-recordings/?chapter=11)

[Try the embedded player at desktop, tablet, and phone widths](https://alex-pennington.github.io/mARScom-recordings/embed.html). This example opens at chapter 11 and uses the frame policy below.

## On marscom.app

The www address redirects to `https://marscom.app/`. On the page that will contain the player, add this directive **inside the existing Content-Security-Policy**. The site's current `default-src 'none'` blocks frames unless the policy allows them.

```http
frame-src https://alex-pennington.github.io/mARScom-recordings/;
```

Keep every other directive. If a page already has a `frame-src` directive, add this source to that directive. A second policy cannot relax the first one. Keep the site's `X-Frame-Options: DENY` header. It controls who may frame marscom.app itself.

Paste the following HTML into the page template.

```html
<iframe
  class="marscom-player"
  src="https://alex-pennington.github.io/mARScom-recordings/?embed=1"
  title="mARScom T6 software test"
  width="100%" height="760"
  loading="lazy"
  allow="fullscreen; clipboard-write"
  allowfullscreen>
</iframe>
```

Add the styling to the site's own stylesheet so it works with `style-src 'self'`.

```css
.marscom-player {
  display: block;
  width: 100%;
  height: 760px;
  border: 0;
  background: #0e1211;
}
@media (max-width: 600px) {
  .marscom-player { height: 680px; }
}
```

The frame adapts to its own width. The chapter list moves below the film on narrow screens. The player needs no scripts on the host page and waits for interaction before requesting the MP4. Clipboard permission supports the copy buttons. Visitors can select the text manually if the browser blocks copying.

## Link to a specific chapter

Open a chapter, select **Share** and check the starting chapter. **Copy link** shares the standalone player. **Copy iframe** supplies the embed for your template. To set the starting point by hand, use a chapter number from 1 through 22.

- [Standalone chapter 7](https://alex-pennington.github.io/mARScom-recordings/?chapter=7)
- Chapter 7 iframe source in HTML `https://alex-pennington.github.io/mARScom-recordings/?embed=1&amp;chapter=7`

The viewer presses Play. The film starts at the selected chapter and continues in order. **Download** offers both the full MP4 and the current chapter as a separate file.

## Playback

**Chapters**, **Shots**, and **Audio** list the original edit points and start times. Search filters the selected list. **Next audio cue** skips to the next modem burst or voice clip. [Chapter 13](https://alex-pennington.github.io/mARScom-recordings/?chapter=13) includes original and decoded voice on both channels, with the modem signal between them in each direction. The opening checks are quiet. Station A receives on the left channel and station B on the right. The [recording notes](output/phase-D/README.md) describe the simulated setup and test exceptions.

With the player focused, use Space or K for play and pause, M for mute, F for fullscreen, and the left and right arrow keys to move five seconds. Focused buttons and form fields keep their standard keyboard behavior.

## Publish changes

The source lives on `main`. GitHub Pages serves the root of `gh-pages`. The publish script reuses the recorded files from the current commit and leaves the working tree alone.

1. If the recording changes, run `python3 player/cues.py` to rebuild the navigation from the offline player, chapter notes, and verified frame counts.
2. Commit and push your changes to `main`. From the repository root on that revision, run `./player/publish.sh` with GitHub write access.
3. Check the [Pages deployment](https://github.com/Alex-Pennington/mARScom-recordings/actions) and try a later chapter in the iframe. The embed URL stays the same.

The site is static. The published files can also be served from a subdirectory on an HTTPS host with MP4 byte-range support. The full recording is about 92 MiB, so monitor GitHub Pages bandwidth if traffic grows.
