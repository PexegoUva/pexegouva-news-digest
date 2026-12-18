(() => {
  const icons = {
    play: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7Z" fill="currentColor"/></svg>',
    pause: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 5h4v14H7zM13 5h4v14h-4z" fill="currentColor"/></svg>',
    volume: '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M4 9v6h4l5 4V5L8 9H4Z"/><path d="M16 9.5a4 4 0 0 1 0 5M18.5 7a7 7 0 0 1 0 10"/></svg>',
    muted: '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M4 9v6h4l5 4V5L8 9H4Z"/><path d="m16 9 5 6M21 9l-5 6"/></svg>',
    expand: '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M8 3H3v5M16 3h5v5M8 21H3v-5M16 21h5v-5"/></svg>',
    youtube: '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="2.5" y="5.5" width="19" height="13" rx="3.5" fill="none" stroke="currentColor" stroke-width="1.9"/><path d="m10 9 5 3-5 3Z" fill="currentColor"/></svg>',
    share: '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><circle cx="18" cy="5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="19" r="2.5"/><path d="m8.2 10.8 7.6-4.5M8.2 13.2l7.6 4.5"/></svg>'
  };
  let apiPromise = null;
  const loadApi = () => {
    if (window.YT && window.YT.Player) return Promise.resolve(window.YT);
    if (apiPromise) return apiPromise;
    apiPromise = new Promise((resolve, reject) => {
      const previous = window.onYouTubeIframeAPIReady;
      window.onYouTubeIframeAPIReady = () => {
        if (typeof previous === 'function') previous();
        resolve(window.YT);
      };
      const script = document.createElement('script');
      script.src = 'https://www.youtube.com/iframe_api';
      script.async = true;
      script.onerror = () => reject(new Error('YouTube player API failed to load'));
      document.head.appendChild(script);
    });
    return apiPromise;
  };
  document.querySelectorAll('.media-embed').forEach((embed) => {
    const frame = embed.querySelector('.media-frame');
    const facade = embed.querySelector('a.media-play[data-media-embed]');
    if (!frame || !facade || embed.querySelector('.media-actions')) return;
    const videoId = facade.getAttribute('data-media-embed') || '';
    if (!/^[A-Za-z0-9_-]{11}$/.test(videoId)) return;
    const title = (facade.getAttribute('aria-label') || 'Embedded video').replace(/^Play video:\s*/, '');
    const watchUrl = 'https://www.youtube.com/watch?v=' + videoId;
    const createAction = (tag, label, icon) => {
      const el = document.createElement(tag);
      el.className = 'media-action';
      if (tag === 'a') {
        el.href = watchUrl;
        el.target = '_blank';
        el.rel = 'noopener noreferrer';
      } else {
        el.type = 'button';
      }
      el.setAttribute('aria-label', label);
      el.title = label;
      el.innerHTML = icons[icon];
      return el;
    };
    const actions = document.createElement('div');
    actions.className = 'media-actions';
    actions.setAttribute('role', 'group');
    actions.setAttribute('aria-label', 'Actions for video: ' + title);
    const playBtn = createAction('button', 'Play video', 'play');
    const muteBtn = createAction('button', 'Mute video', 'volume');
    const fullBtn = createAction('button', 'Fullscreen', 'expand');
    const watchLink = createAction('a', 'Watch on YouTube', 'youtube');
    const shareBtn = createAction('button', 'Share or copy link', 'share');
    const status = document.createElement('span');
    status.className = 'media-action-status';
    status.setAttribute('role', 'status');
    status.setAttribute('aria-live', 'polite');
    muteBtn.disabled = true;
    if (!frame.requestFullscreen && !frame.webkitRequestFullscreen) fullBtn.hidden = true;
    actions.append(playBtn, muteBtn, fullBtn, watchLink, shareBtn, status);
    frame.insertAdjacentElement('afterend', actions);
    let player = null;
    let playerReady = false;
    let playing = false;
    let muted = false;
    let loading = false;
    let pendingAction = 'play';
    let statusTimer = null;
    const updatePlay = (isPlaying) => {
      playing = isPlaying;
      const label = isPlaying ? 'Pause video' : 'Play video';
      playBtn.setAttribute('aria-label', label);
      playBtn.title = label;
      playBtn.innerHTML = icons[isPlaying ? 'pause' : 'play'];
    };
    const updateMute = (isMuted) => {
      muted = isMuted;
      const label = isMuted ? 'Unmute video' : 'Mute video';
      muteBtn.setAttribute('aria-label', label);
      muteBtn.title = label;
      muteBtn.innerHTML = icons[isMuted ? 'muted' : 'volume'];
    };
    const fallback = () => {
      const iframe = document.createElement('iframe');
      iframe.src = 'https://www.youtube-nocookie.com/embed/' + encodeURIComponent(videoId) + '?autoplay=1&rel=0';
      iframe.title = title;
      iframe.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share';
      iframe.referrerPolicy = 'strict-origin-when-cross-origin';
      iframe.setAttribute('allowfullscreen', '');
      frame.replaceChildren(iframe);
      frame.classList.remove('is-loading');
      frame.removeAttribute('aria-busy');
      playBtn.disabled = true;
      muteBtn.disabled = true;
      status.textContent = 'Use YouTube controls';
    };
    const startPlayer = (action) => {
      if (player || loading) return;
      loading = true;
      pendingAction = action || 'play';
      frame.classList.add('is-loading');
      frame.setAttribute('aria-busy', 'true');
      loadApi().then((YT) => {
        const mount = document.createElement('div');
        frame.replaceChildren(mount);
        player = new YT.Player(mount, {
          videoId,
          width: '100%',
          height: '100%',
          playerVars: { autoplay: 1, rel: 0, playsinline: 1 },
          events: {
            onReady: (event) => {
              loading = false;
              playerReady = true;
              frame.classList.remove('is-loading');
              frame.removeAttribute('aria-busy');
              muteBtn.disabled = false;
              if (pendingAction === 'pause') event.target.pauseVideo(); else event.target.playVideo();
              updatePlay(pendingAction !== 'pause');
            },
            onStateChange: (event) => {
              const state = event.data;
              if (state === YT.PlayerState.PLAYING || state === YT.PlayerState.BUFFERING) updatePlay(true);
              else if (state === YT.PlayerState.PAUSED || state === YT.PlayerState.ENDED || state === YT.PlayerState.CUED) updatePlay(false);
              if (state === YT.PlayerState.PLAYING && typeof event.target.isMuted === 'function') updateMute(event.target.isMuted());
            }
          }
        });
      }).catch(() => {
        loading = false;
        fallback();
      });
    };
    facade.addEventListener('click', (event) => {
      if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      startPlayer('play');
    });
    playBtn.addEventListener('click', () => {
      if (!player || !playerReady) {
        startPlayer(playing ? 'pause' : 'play');
        return;
      }
      if (playing) player.pauseVideo(); else player.playVideo();
    });
    muteBtn.addEventListener('click', () => {
      if (!player || !playerReady) return;
      if (muted) player.unMute(); else player.mute();
      updateMute(!muted);
    });
    const isFullscreen = () => document.fullscreenElement === frame || document.webkitFullscreenElement === frame;
    const updateFull = () => {
      const label = isFullscreen() ? 'Exit fullscreen' : 'Fullscreen';
      fullBtn.setAttribute('aria-label', label);
      fullBtn.title = label;
    };
    fullBtn.addEventListener('click', () => {
      if (!player || !playerReady) startPlayer('play');
      if (isFullscreen()) {
        try {
          const exit = document.exitFullscreen || document.webkitExitFullscreen;
          if (exit) exit.call(document);
        } catch (error) {}
        return;
      }
      try {
        const request = frame.requestFullscreen || frame.webkitRequestFullscreen;
        if (request) {
          const result = request.call(frame);
          if (result && typeof result.catch === 'function') result.catch(() => {});
        }
      } catch (error) {}
    });
    document.addEventListener('fullscreenchange', updateFull);
    document.addEventListener('webkitfullscreenchange', updateFull);
    const flashStatus = (text) => {
      status.textContent = text;
      if (statusTimer) clearTimeout(statusTimer);
      statusTimer = setTimeout(() => { status.textContent = ''; }, 2400);
    };
    shareBtn.addEventListener('click', async () => {
      if (navigator.share) {
        try {
          await navigator.share({ title, url: watchUrl });
          return;
        } catch (error) {
          if (error && error.name === 'AbortError') return;
        }
      }
      try {
        if (navigator.clipboard && navigator.clipboard.writeText) {
          await navigator.clipboard.writeText(watchUrl);
        } else {
          const input = document.createElement('textarea');
          input.value = watchUrl;
          input.setAttribute('readonly', '');
          input.style.position = 'fixed';
          input.style.opacity = '0';
          document.body.appendChild(input);
          input.select();
          document.execCommand('copy');
          input.remove();
        }
        flashStatus('Video link copied');
      } catch (error) {
        window.prompt('Copy video link', watchUrl);
      }
    });
  });
})();
