'use strict';

const byId = id => document.getElementById(id);
const video = byId('film');
const player = byId('player');
const seek = byId('seek');
const list = byId('list');
const query = byId('query');
const modes = [...byId('modes').children];
const params = new URLSearchParams(location.search);
const { chapters, fps, frames } = recording;
const duration = frames / fps;
const shots = chapters.flatMap((chapter, i) =>
  chapter.shots.map(([start, name, note, type]) => ({start, name, note, type, chapter: i})));
const audio = shots.filter(shot => shot.type === 'audio' || shot.type === 'speech');
const tracks = [chapters, shots, audio];
const labels = ['Chapters', 'Shots', 'Audio'];
const mediaURL = byId('full-film').href;
const pad = n => String(n).padStart(2, '0');
const clock = seconds => pad(Math.floor(seconds / 60)) + ':' + pad(Math.floor(seconds) % 60);
const atFrame = (entries, frame) => entries.findLastIndex(item => item.start <= frame);
const clamp = n => Math.max(0, Math.min(duration, n));
const start = Number(params.get('chapter'));
const initial = Number.isInteger(start) && start >= 1 && start <= chapters.length ? start - 1 : 0;
const embedded = window.self !== window.top || params.get('embed') === '1';
document.documentElement.classList.toggle('embed', embedded);

let chapter = -1;
let mode = 0;
let active = null;
let waitingAt = chapters[initial].start / fps;
let lastVolume = 1;
let loadingTimer;
const now = () => waitingAt ?? video.currentTime;
const frame = () => Math.floor(now() * fps + .001);
const rows = new Map();

function icon(button, symbol, label) {
  button.querySelector('use').setAttribute('href', '#' + symbol);
  button.title = label;
  button.setAttribute('aria-label', label);
}

function render() {
  const filter = query.value.trim().toLowerCase();
  const fragment = document.createDocumentFragment();
  active = null;
  rows.clear();
  tracks[mode].forEach((entry, i) => {
    const index = pad(i + 1);
    const receive = mode === 2 && entry.note.startsWith('Receive ');
    const title = receive ? entry.note : entry.name;
    const detail = mode === 2 ? pad(entry.chapter + 1) + ' · ' + (receive ? entry.name : entry.note) : entry.note;
    const timestamp = clock(Math.round(entry.start / fps));
    if (filter && ![index, title, detail, timestamp].join(' ').toLowerCase().includes(filter)) return;
    const row = document.createElement('button');
    row.className = 'cue';
    row.innerHTML = '<span class="index"></span><span></span><time></time>';
    row.firstChild.textContent = index;
    row.dataset.num = index;
    row.children[1].textContent = title;
    if (detail) {
      const small = document.createElement('small');
      small.textContent = detail;
      row.children[1].append(small);
    }
    row.lastChild.textContent = timestamp;
    row.onclick = () => go(entry.start / fps, true);
    fragment.append(row);
    rows.set(entry, row);
  });
  if (!rows.size) {
    const message = document.createElement('p');
    message.className = 'empty';
    message.textContent = 'No matching ' + labels[mode].toLowerCase() + '.';
    fragment.append(message);
  }
  list.replaceChildren(fragment);
  list.scrollTop = 0;
  markCue();
  revealNextAudio();
}

function revealNextAudio() {
  if (mode !== 2 || active || query.value.trim()) return;
  const next = rows.get(audio.find(cue => cue.start >= frame()));
  if (next) list.scrollTop = next.offsetTop;
}

function markCue() {
  // In the audio view mark only recorded audio, never the silence between them.
  const track = mode === 2 ? shots : tracks[mode];
  const entry = track[atFrame(track, frame())];
  const current = rows.get(entry);
  if (current === active) return;
  if (active) {
    active.removeAttribute('aria-current');
    active.firstChild.textContent = active.dataset.num;
  }
  active = current;
  if (!active) return;
  active.setAttribute('aria-current', 'true');
  active.firstChild.innerHTML = '<svg aria-hidden="true"><use href="#wave"/></svg>';
  revealActive();
}

// A responsive host can resize the iframe without a change in playback position.
function revealActive() {
  if (!active || !list.clientHeight) return;
  if (active.offsetTop < list.scrollTop ||
      active.offsetTop + active.offsetHeight > list.scrollTop + list.clientHeight) {
    const visible = Math.floor(list.clientHeight / active.offsetHeight);
    list.scrollTop = active.offsetTop - Math.floor(visible / 3) * active.offsetHeight;
  }
}
if (window.ResizeObserver) new ResizeObserver(revealActive).observe(list);

function sync() {
  const n = frame();
  const i = Math.max(0, atFrame(chapters, n));
  const changed = i !== chapter;
  if (changed) {
    chapter = i;
    const current = chapters[i];
    byId('position').textContent = 'Chapter ' + pad(i + 1) + ' / ' + chapters.length;
    byId('current-title').textContent = current.name;
    byId('description').textContent = current.description;
    byId('clip').href = 'output/phase-D/chapters/' + current.file + (current.file === '13-voice.mp4' ? '?v=6f270b063cd9' : '');
    byId('clip').firstChild.textContent = 'Chapter ' + pad(i + 1);
    byId('skip').disabled = i === chapters.length - 1;
    byId('prev').disabled = i === 0;
  }
  byId('transmit').disabled = n >= audio[audio.length - 1].start;
  seek.value = now();
  byId('fill').style.width = (100 * now() / duration) + '%';
  byId('elapsed').textContent = clock(waitingAt === null ? now() : Math.round(waitingAt));
  seek.setAttribute('aria-valuetext', clock(now()) + ' · ' + chapters[i].name);
  markCue();
  if (changed) revealNextAudio();
}

function selectMode(i) {
  mode = i;
  modes.forEach((b, j) => b.setAttribute('aria-pressed', String(j === i)));
  list.setAttribute('aria-label', labels[i]);
  const placeholder = 'Search ' + labels[i].toLowerCase();
  query.placeholder = byId('find').title = placeholder;
  for (const element of [query, byId('find')]) element.setAttribute('aria-label', placeholder);
  render();
}
modes.forEach((button, i) => button.onclick = () => selectMode(i));
function search(open) {
  byId('filter').hidden = !open;
  byId('find').hidden = byId('modes').hidden = open;
  if (open) query.focus();
  else {
    query.value = '';
    render();
    byId('find').focus();
  }
}
byId('find').onclick = () => search(true);
byId('clear').onclick = () => search(false);
query.oninput = render;

function spinner(show) {
  clearTimeout(loadingTimer);
  byId('loading').hidden = true;
  if (show) loadingTimer = setTimeout(() => { byId('loading').hidden = false; }, 300);
}

function failed() {
  spinner(false);
  byId('problem').hidden = false;
  byId('fallback').href = mediaURL;
}

function play() {
  video.play().catch(error => {
    if (error.name === 'AbortError') return;
    if (error.name === 'NotAllowedError') spinner(false);
    else failed();
  });
}

function go(seconds, autoplay) {
  byId('poster').hidden = true;
  byId('problem').hidden = true;
  if (video.error) video.removeAttribute('src');
  if (!video.hasAttribute('src')) {
    spinner(true);
    video.src = mediaURL;
    video.preload = 'auto';
    video.load();
  }
  if (video.readyState < 1) {
    // Apply deep links once the MP4 time base is available, including a first tap on mobile.
    waitingAt = clamp(seconds);
  } else {
    waitingAt = null;
    video.currentTime = clamp(seconds);
  }
  if (autoplay) play();
  sync();
}

function toggle() {
  if (document.activeElement === byId('watch')) player.focus({preventScroll: true});
  if (!video.paused) video.pause();
  else if (!video.hasAttribute('src') || video.error || video.ended) go(video.ended ? 0 : now(), true);
  else play();
}

video.onloadedmetadata = () => {
  if (waitingAt !== null) {
    const seconds = waitingAt;
    waitingAt = null;
    if (seconds) video.currentTime = seconds;
  }
  video.playbackRate = Number(byId('speed').value);
  sync();
};
video.onplay = () => icon(byId('toggle'), 'pause', 'Pause');
video.onpause = () => icon(byId('toggle'), 'play', 'Play');
video.onwaiting = () => spinner(true);
video.oncanplay = video.onplaying = () => spinner(false);
video.onerror = failed;
video.ontimeupdate = video.onseeked = sync;
video.onended = sync;
byId('poster').onclick = byId('toggle').onclick = video.onclick = toggle;
byId('retry').onclick = () => go(now(), true);
byId('prev').onclick = () => go(chapters[chapter - 1].start / fps, true);
byId('skip').onclick = () => go(chapters[chapter + 1].start / fps, true);
byId('transmit').onclick = () => {
  const next = audio.find(s => s.start > frame());
  if (next) go(next.start / fps, true);
};
seek.max = duration;
seek.oninput = () => go(Number(seek.value), false);
for (const {start} of chapters.slice(1)) {
  const marker = document.createElement('i');
  marker.style.left = (start / frames * 100) + '%';
  byId('divisions').append(marker);
}
seek.onpointermove = event => {
  if (event.pointerType !== 'mouse') return;
  const hint = byId('hint');
  const box = seek.getBoundingClientRect();
  const x = event.clientX - box.left;
  const seconds = clamp(duration * (x - 6) / (box.width - 12));
  const i = atFrame(chapters, seconds * fps);
  hint.textContent = clock(seconds) + ' · ' + chapters[i].name;
  hint.hidden = false;
  hint.style.left = Math.max(0, Math.min(x - hint.offsetWidth / 2, box.width - hint.offsetWidth - 12)) + 'px';
};
seek.onpointerleave = () => { byId('hint').hidden = true; };

function mute() {
  if (video.volume === 0) {
    video.volume = lastVolume;
    video.muted = false;
  } else video.muted = !video.muted;
}
byId('level').oninput = e => {
  video.muted = false;
  video.volume = Number(e.target.value);
};
byId('volume').onclick = mute;
video.onvolumechange = () => {
  const silent = video.muted || !video.volume;
  if (video.volume) lastVolume = video.volume;
  icon(byId('volume'), silent ? 'muted' : 'speaker', silent ? 'Unmute' : 'Mute');
  byId('level').value = silent ? 0 : video.volume;
};
byId('speed').onchange = e => {
  video.defaultPlaybackRate = video.playbackRate = Number(e.target.value);
  e.target.nextElementSibling.textContent = e.target.selectedOptions[0].textContent;
};

const full = byId('fullscreen');
if (!document.fullscreenEnabled && !video.webkitEnterFullscreen) full.hidden = true;
full.onclick = async () => {
  try {
    if (document.fullscreenElement) await document.exitFullscreen();
    else if (document.fullscreenEnabled) await player.requestFullscreen();
    else {
      if (!video.hasAttribute('src')) go(now(), true);
      if (video.readyState >= 1) video.webkitEnterFullscreen();
      else video.addEventListener('loadedmetadata', () => video.webkitEnterFullscreen(), {once: true});
    }
  } catch {
    full.hidden = true;
  }
};
document.onfullscreenchange = () => {
  if (document.fullscreenElement) icon(full, 'shrink', 'Exit fullscreen');
  else icon(full, 'expand', 'Fullscreen');
};
const files = byId('files');
function downloads(open) {
  files.hidden = !open;
  byId('open-download').setAttribute('aria-expanded', String(open));
}
byId('open-download').onclick = () => downloads(files.hidden);
document.addEventListener('click', e => {
  if (!e.target.closest('#open-download')) downloads(false);
});
document.addEventListener('focusin', e => {
  if (!e.target.closest('.downloads')) downloads(false);
});
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && !files.hidden) {
    downloads(false);
    byId('open-download').focus();
  } else if (e.key === 'Escape' && !byId('filter').hidden) search(false);
  if (e.altKey || e.metaKey || e.ctrlKey || e.target.closest('input,select,textarea,dialog,button,a')) return;
  switch (e.key.toLowerCase()) {
    case ' ': case 'k': toggle(); break;
    case 'm': mute(); break;
    case 'f': full.click(); break;
    case 'arrowleft': go(now() - 5, false); break;
    case 'arrowright': go(now() + 5, false); break;
    default: return;
  }
  e.preventDefault();
});

const sharing = byId('sharing');
let sharedChapter;
function links() {
  const base = location.protocol === 'file:' ?
    'https://alex-pennington.github.io/mARScom-recordings/' : new URL('./', location.href).href;
  const chapterParam = byId('specific').checked ? sharedChapter + 1 : '';
  byId('url').value = base + (chapterParam ? '?chapter=' + chapterParam : '');
  const embed = base + '?embed=1' + (chapterParam ? '&amp;chapter=' + chapterParam : '');
  byId('snippet').value = '<iframe class="marscom-player" src="' + embed + '" title="mARScom T6 software test" width="100%" height="760" loading="lazy" allow="fullscreen; clipboard-write" allowfullscreen></iframe>';
  byId('notice').textContent = '';
}
byId('open-share').onclick = () => {
  sharedChapter = chapter;
  byId('specific').checked = sharedChapter !== 0;
  byId('specific').nextElementSibling.textContent = 'Start at chapter ' + pad(chapter + 1) + ' · ' + chapters[chapter].name;
  links();
  sharing.showModal();
};
byId('specific').onchange = links;
byId('dismiss').onclick = () => sharing.close();
sharing.onclick = e => { if (e.target === sharing) sharing.close(); };
for (const button of document.querySelectorAll('.copy')) {
  button.onclick = async () => {
    const field = byId(button.dataset.copy);
    try {
      await navigator.clipboard.writeText(field.value);
      byId('notice').textContent = field.id === 'url' ? 'Link copied.' : 'Iframe copied.';
    } catch {
      field.select();
      byId('notice').textContent = 'Copy the selected text with your device’s copy command.';
    }
  };
}
if (initial) {
  byId('poster').querySelector('h1').textContent = chapters[initial].name;
  byId('poster').querySelector('.eyebrow').lastChild.textContent = ' T6 · Chapter ' + pad(initial + 1);
  byId('watch').querySelector('span').textContent = 'Play from here';
  byId('runtime').textContent = clock(Math.round(waitingAt));
}
selectMode(0);
sync();
