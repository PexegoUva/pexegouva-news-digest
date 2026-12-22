(() => {
  'use strict';

  const all = (selector, root = document) => Array.from(root.querySelectorAll(selector));
  const one = (selector, root = document) => root.querySelector(selector);
  const prefersReducedMotion = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  const mobileBar = one('.mobile-bar');
  const setNavHeight = () => {
    const visible = mobileBar && getComputedStyle(mobileBar).display !== 'none';
    document.documentElement.style.setProperty('--nav-h', (visible ? mobileBar.getBoundingClientRect().height : 0) + 'px');
  };
  setNavHeight();
  window.addEventListener('resize', setNavHeight);
  if (mobileBar && 'ResizeObserver' in window) new ResizeObserver(setNavHeight).observe(mobileBar);

  const sidebar = document.getElementById('sidebar');
  const menuToggle = one('.menu-toggle');
  const scrim = one('.nav-scrim');
  const closeButton = one('.sidebar-close');
  const mobileQuery = window.matchMedia('(max-width: 1024px)');
  let lastFocus = null;

  const setDrawerOpen = (open) => {
    if (!sidebar) return;
    const isOpen = sidebar.classList.contains('open');
    if (isOpen === open) return;
    sidebar.classList.toggle('open', open);
    document.body.classList.toggle('drawer-open', open);
    if (menuToggle) menuToggle.setAttribute('aria-expanded', String(open));
    if (open) {
      lastFocus = document.activeElement;
      const target = closeButton || sidebar.querySelector('a[href], button');
      if (target) {
        requestAnimationFrame(() => {
          if (sidebar.classList.contains('open')) target.focus({ preventScroll: true });
        });
      }
    } else if (lastFocus && mobileQuery.matches && typeof lastFocus.focus === 'function') {
      lastFocus.focus({ preventScroll: true });
    }
  };

  if (menuToggle) menuToggle.addEventListener('click', () => setDrawerOpen(!sidebar.classList.contains('open')));
  if (scrim) scrim.addEventListener('click', () => setDrawerOpen(false));
  if (closeButton) closeButton.addEventListener('click', () => setDrawerOpen(false));
  if (sidebar) {
    sidebar.addEventListener('click', (event) => {
      const link = event.target.closest('a[href]');
      if (link && mobileQuery.matches) setDrawerOpen(false);
    });
  }
  document.addEventListener('keydown', (event) => {
    if (!sidebar || !sidebar.classList.contains('open')) return;
    if (event.key === 'Escape') {
      event.preventDefault();
      setDrawerOpen(false);
      return;
    }
    if (event.key !== 'Tab') return;
    const focusables = all('a[href], button:not([disabled])', sidebar).filter((el) => el.getClientRects().length > 0);
    if (!focusables.length) return;
    const first = focusables[0];
    const last = focusables[focusables.length - 1];
    if (event.shiftKey && document.activeElement === first) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault();
      first.focus();
    }
  });
  const onBreakpointChange = (event) => {
    if (!event.matches) setDrawerOpen(false);
  };
  if (mobileQuery.addEventListener) mobileQuery.addEventListener('change', onBreakpointChange);
  else if (mobileQuery.addListener) mobileQuery.addListener(onBreakpointChange);

  const progress = one('.read-progress span');
  const toTop = one('.to-top');
  const root = document.documentElement;
  const onScroll = () => {
    const max = root.scrollHeight - window.innerHeight;
    if (progress) {
      const ratio = max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
      progress.style.transform = 'scaleX(' + ratio + ')';
    }
    if (toTop) toTop.classList.toggle('visible', window.scrollY > 640);
  };
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);
  onScroll();
  if (toTop) {
    toTop.addEventListener('click', () => {
      window.scrollTo({ top: 0, behavior: prefersReducedMotion() ? 'auto' : 'smooth' });
    });
  }

  const tocGroups = [
    { links: all('.side-toc a[href^="#"]'), autoScroll: true },
    { links: all('nav.toc a[href^="#"]'), autoScroll: false },
  ].map((group) => ({
    ...group,
    items: group.links.map((link) => ({
      link,
      target: document.getElementById((link.getAttribute('href') || '').slice(1)),
    })).filter((item) => item.target),
  })).filter((group) => group.items.length);

  if (tocGroups.length) {
    const updateActiveToc = () => {
      const offset = mobileBar && getComputedStyle(mobileBar).display !== 'none' ? mobileBar.offsetHeight : 0;
      const threshold = offset + 110;
      tocGroups.forEach((group) => {
        let activeId = '';
        group.items.forEach(({ target }) => {
          if (target.hidden || target.closest('[hidden]')) return;
          if (target.getBoundingClientRect().top <= threshold) activeId = target.id;
        });
        group.items.forEach(({ link, target }) => {
          const active = target.id === activeId;
          if (link.classList.contains('active') === active) return;
          link.classList.toggle('active', active);
          if (active) link.setAttribute('aria-current', 'location');
          else link.removeAttribute('aria-current');
        });
        if (!group.autoScroll || !sidebar || prefersReducedMotion() || !window.matchMedia('(min-width: 1025px)').matches) return;
        const activeLink = group.items.find(({ target }) => target.id === activeId)?.link;
        if (!activeLink || sidebar.scrollHeight <= sidebar.clientHeight) return;
        const sideBox = sidebar.getBoundingClientRect();
        const linkBox = activeLink.getBoundingClientRect();
        const linkTop = linkBox.top - sideBox.top + sidebar.scrollTop;
        const linkBottom = linkTop + linkBox.height;
        if (linkTop < sidebar.scrollTop + 12) sidebar.scrollTo({ top: Math.max(0, linkTop - 12), behavior: 'smooth' });
        else if (linkBottom > sidebar.scrollTop + sidebar.clientHeight - 12) sidebar.scrollTo({ top: linkBottom - sidebar.clientHeight + 12, behavior: 'smooth' });
      });
    };
    let tocTicking = false;
    const requestTocUpdate = () => {
      if (tocTicking) return;
      tocTicking = true;
      requestAnimationFrame(() => {
        tocTicking = false;
        updateActiveToc();
      });
    };
    window.addEventListener('scroll', requestTocUpdate, { passive: true });
    window.addEventListener('resize', requestTocUpdate);
    requestTocUpdate();
  }

  const openTargetDetails = (target) => {
    if (!target) return;
    let node = target;
    while (node) {
      if (node.tagName === 'DETAILS' && node.classList.contains('fold')) node.open = true;
      node = node.parentElement;
    }
    if (target.matches('section')) {
      const direct = target.querySelector(':scope > details.fold');
      if (direct) direct.open = true;
    }
  };
  const openHashTarget = () => {
    const hash = decodeURIComponent((location.hash || '').slice(1));
    if (!hash) return;
    const target = document.getElementById(hash);
    if (!target) return;
    openTargetDetails(target);
    target.scrollIntoView({ behavior: 'instant' });
  };
  document.addEventListener('click', (event) => {
    const link = event.target.closest('a[href^="#"]');
    if (!link) return;
    const hash = decodeURIComponent((link.getAttribute('href') || '').slice(1));
    if (hash) openTargetDetails(document.getElementById(hash));
  });
  window.addEventListener('hashchange', openHashTarget);

  const TARGET_SELECTOR = '.card, .video-card, .takeaway, .game-card, .tl-card, .stat-tile, .chart-card, .thread-card, .spec-card, .ilvl-tile, .kpi';
  const WRAPPER_SELECTOR = '.grid, .video-grid, .deep-summary, .tl-grid, .mmo-board, .stat-grid, .chart-grid, .top5-grid, .takeaway-grid, .spec-grid, .ilvl-grid, .thread-grid, .vg-two, .playbook-stack, .feedback-grid';
  const filterInput = document.getElementById('digest-filter');

  if (filterInput) {
    const clearButton = document.getElementById('digest-filter-clear');
    const status = document.getElementById('digest-filter-status');
    const empty = document.getElementById('digest-filter-empty');
    const kbdHint = document.getElementById('digest-filter-kbd');
    const targets = all(TARGET_SELECTOR);
    const wrappers = all(WRAPPER_SELECTOR);
    const headings = all('h3').filter((heading) => !heading.closest('.card, .video-card, .deep-summary, .game-card, .tl-card'));
    const sectionHeads = all('.section-head').filter((head) => !head.closest('summary'));
    const sections = all('main > section').filter((section) => section.querySelector(TARGET_SELECTOR));
    const summaries = all('.summary');
    const notes = all('.data-note, .note');
    const foldDetails = all('details.fold');
    const foldState = new Map();
    let filterWasActive = false;

    const targetsIn = (node) => {
      if (node.matches(TARGET_SELECTOR)) return [node];
      return all(TARGET_SELECTOR, node);
    };

    const applyFilter = () => {
      const query = filterInput.value.trim().toLowerCase();
      const active = query.length > 0;
      document.body.classList.toggle('is-filtering', active);
      if (active && !filterWasActive) {
        foldState.clear();
        foldDetails.forEach((details) => foldState.set(details, details.open));
      }

      targets.forEach((el) => {
        el.hidden = active && !el.textContent.toLowerCase().includes(query);
      });

      wrappers.forEach((wrapper) => {
        if (!active) {
          wrapper.hidden = false;
          return;
        }
        const inner = all(TARGET_SELECTOR, wrapper);
        wrapper.hidden = inner.length > 0 && inner.every((el) => el.hidden || el.closest('[hidden]'));
      });

      summaries.forEach((summary) => { summary.hidden = active; });
      notes.forEach((note) => { note.hidden = active; });

      headings.forEach((heading) => {
        if (!active) {
          heading.hidden = false;
          return;
        }
        let sawTarget = false;
        let hasVisible = false;
        let el = heading.nextElementSibling;
        while (el && !el.matches('h2, h3, section, .section-head')) {
          const found = targetsIn(el);
          if (found.length) {
            sawTarget = true;
            if (found.some((item) => !item.hidden && !item.closest('[hidden]'))) hasVisible = true;
          }
          if (hasVisible) break;
          el = el.nextElementSibling;
        }
        heading.hidden = sawTarget && !hasVisible;
      });

      sectionHeads.forEach((head) => {
        if (!active) {
          head.hidden = false;
          return;
        }
        let sawTarget = false;
        let hasVisible = false;
        let el = head.nextElementSibling;
        while (el) {
          if (el.matches('section')) break;
          if (el.matches('.section-head')) break;
          const found = targetsIn(el);
          if (found.length) {
            sawTarget = true;
            if (found.some((item) => !item.hidden && !item.closest('[hidden]'))) hasVisible = true;
          }
          if (hasVisible) break;
          el = el.nextElementSibling;
        }
        head.hidden = sawTarget && !hasVisible;
      });

      sections.forEach((section) => {
        if (!active) {
          section.hidden = false;
          return;
        }
        const inner = all(TARGET_SELECTOR, section);
        section.hidden = inner.length > 0 && inner.every((el) => el.hidden || el.closest('[hidden]'));
      });

      if (active) {
        foldDetails.forEach((details) => {
          if (details.hidden || details.closest('[hidden]')) return;
          const inner = targetsIn(details);
          if (inner.some((el) => !el.hidden && !el.closest('[hidden]'))) details.open = true;
        });
      } else if (filterWasActive) {
        foldState.forEach((open, details) => { details.open = open; });
      }
      filterWasActive = active;

      const count = targets.filter((el) => !el.hidden && !el.closest('[hidden]')).length;
      if (clearButton) clearButton.hidden = !active;
      if (kbdHint) kbdHint.hidden = active;
      if (!active) {
        if (status) status.textContent = '';
        if (empty) empty.hidden = true;
        return;
      }
      if (status) status.textContent = count === 0 ? 'No matches' : count + (count === 1 ? ' match' : ' matches');
      if (empty) empty.hidden = count !== 0;
    };

    filterInput.addEventListener('input', applyFilter);
    filterInput.addEventListener('search', applyFilter);
    filterInput.addEventListener('keydown', (event) => {
      if (event.key === 'Escape') {
        filterInput.value = '';
        applyFilter();
        filterInput.blur();
      }
    });
    if (clearButton) {
      clearButton.addEventListener('click', () => {
        filterInput.value = '';
        applyFilter();
        filterInput.focus();
      });
    }
    document.addEventListener('keydown', (event) => {
      if (event.key !== '/' || event.metaKey || event.ctrlKey || event.altKey) return;
      const el = document.activeElement;
      if (el && (el.matches('input, textarea, select') || el.isContentEditable)) return;
      event.preventDefault();
      filterInput.focus();
      filterInput.select();
    });

    all('.side-toc a[href^="#"], nav.toc a[href^="#"]').forEach((link) => {
      link.addEventListener('click', () => {
        const target = document.getElementById((link.getAttribute('href') || '').slice(1));
        if (filterInput.value.trim() && target && (target.hidden || target.closest('[hidden]'))) {
          filterInput.value = '';
          applyFilter();
        }
      });
    });
  }

  const mediaIsAdvanced = document.body.dataset.mediaActions === 'on';
  if (!mediaIsAdvanced) {
    all('a.media-play[data-media-embed]').forEach((link) => {
      link.addEventListener('click', (event) => {
        if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
        const id = link.getAttribute('data-media-embed') || '';
        if (!/^[A-Za-z0-9_-]{11}$/.test(id)) return;
        event.preventDefault();
        const frame = link.closest('.media-frame');
        if (!frame) return;
        const label = (link.getAttribute('aria-label') || 'Embedded video').replace(/^Play video:\s*/, '');
        const iframe = document.createElement('iframe');
        iframe.src = 'https://www.youtube-nocookie.com/embed/' + id + '?autoplay=1&rel=0&controls=1&playsinline=1';
        iframe.title = label;
        iframe.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share';
        iframe.referrerPolicy = 'strict-origin-when-cross-origin';
        iframe.setAttribute('allowfullscreen', '');
        iframe.addEventListener('load', () => frame.classList.remove('is-loading'), { once: true });
        frame.classList.add('is-loading');
        link.replaceWith(iframe);
        iframe.focus({ preventScroll: true });
      });
    });
  }

  const topStories = all('#world-top .top-story');
  topStories.forEach((card, index) => {
    card.classList.toggle('featured', index === 0);
  });

  all('.card, .tl-card, .game-card, .chart-card, .top-story').forEach((card) => {
    if (card.querySelector('.media-frame img, .media-frame iframe, .media-frame video, .card-photo img')) card.classList.add('has-media');
    const rank = card.querySelector('.rank-badge');
    if (rank && !card.dataset.rank) card.dataset.rank = rank.textContent.trim();
    all('.media-frame img', card).forEach((img) => {
      if (!img.getAttribute('loading')) img.loading = 'lazy';
      img.decoding = 'async';
      img.addEventListener('error', () => {
        const frame = img.closest('.media-frame');
        if (frame) frame.classList.add('media-fallback');
        img.hidden = true;
      }, { once: true });
    });
  });

  all('.card-photo img').forEach((img) => {
    if (!img.getAttribute('loading')) img.loading = 'lazy';
    img.decoding = 'async';
    img.addEventListener('error', () => {
      const figure = img.closest('.card-photo');
      if (!figure) return;
      const card = figure.closest('.has-media');
      figure.remove();
      if (card && !card.querySelector('.media-frame, .card-photo')) card.classList.remove('has-media');
    }, { once: true });
  });

  const makeCollapsible = (paragraph, threshold, className) => {
    if (!paragraph || paragraph.dataset.collapsible === 'done') return;
    const text = paragraph.textContent.trim();
    if (text.length <= threshold) return;
    if (paragraph.querySelector('a[href], button, iframe, video, input, select, textarea')) return;
    paragraph.dataset.collapsible = 'done';
    paragraph.classList.add('is-clamped');
    if (className) paragraph.classList.add(className);
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'text-toggle';
    button.textContent = 'Read more';
    button.setAttribute('aria-expanded', 'false');
    if (!paragraph.id) paragraph.id = 'clamp-' + Math.random().toString(36).slice(2, 9);
    button.setAttribute('aria-controls', paragraph.id);
    button.addEventListener('click', () => {
      const expanded = button.getAttribute('aria-expanded') === 'true';
      paragraph.classList.toggle('is-clamped', expanded);
      button.setAttribute('aria-expanded', String(!expanded));
      button.textContent = expanded ? 'Read more' : 'Show less';
    });
    paragraph.insertAdjacentElement('afterend', button);
  };

  const fitToggle = (story) => {
    const button = one('.story-toggle', story);
    const lede = one('.story-lede', story);
    if (!button || !lede || one('.story-extra', story) || story.classList.contains('is-open') || !lede.clientHeight) return;
    button.hidden = lede.scrollHeight <= lede.clientHeight + 1;
  };
  const fitToggles = (root = document) => all('.card.story', root).forEach(fitToggle);
  fitToggles();
  window.addEventListener('resize', () => fitToggles());
  document.addEventListener('toggle', (event) => fitToggles(event.target), true);
  document.addEventListener('click', (event) => {
    const button = event.target.closest('.story-toggle');
    const story = button && button.closest('.story');
    if (!story) return;
    const open = story.classList.toggle('is-open');
    button.setAttribute('aria-expanded', String(open));
    button.textContent = open ? 'Show less' : button.dataset.more;
  });

  all('.deep-summary .takeaway p').forEach((paragraph) => {
    const clamped = paragraph.classList.contains('is-clamped');
    if (clamped) return;
    const text = paragraph.textContent.trim();
    if (text.length <= 420) return;
    makeCollapsible(paragraph, 420);
    if (paragraph.classList.contains('is-clamped')) paragraph.classList.add('is-clamped-long');
  });

  openHashTarget();

  if ('serviceWorker' in navigator && location.protocol === 'https:') {
    window.addEventListener('load', () => navigator.serviceWorker.register('./sw.js').catch(() => {}));
  }
})();
