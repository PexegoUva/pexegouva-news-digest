(() => {
  const data = window.WOW_BOSS_DETAILS;
  const modal = document.getElementById('boss-modal');
  const dialog = modal && modal.querySelector('.boss-modal-dialog');
  const modalBody = document.getElementById('boss-modal-body');
  if (!data || !data.bosses || !modal || !dialog || !modalBody) return;

  let lastFocus = null;

  const make = (tag, className, text) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== null) node.textContent = text;
    return node;
  };

  const externalLink = (href, text, className) => {
    const link = make('a', className, text);
    link.href = href;
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
    return link;
  };

  const safeColor = (value) => (typeof value === 'string' && /^#[0-9a-f]{3,8}$/i.test(value) ? value : null);

  const initials = (name) => name.split(/\s+/).filter(Boolean).slice(0, 2).map((part) => part[0]).join('').toUpperCase();

  const artFallback = (name, label) => {
    const wrap = make('div', 'boss-modal-art-fallback');
    wrap.append(make('span', 'boss-fallback-mark', initials(name)));
    wrap.append(make('span', 'boss-fallback-label', label));
    return wrap;
  };

  const statGrid = (stats, className) => {
    const grid = make('div', className || 'boss-modal-stats');
    stats.forEach(({ label, value }) => {
      const card = make('div', 'boss-modal-stat');
      card.append(make('span', 'boss-modal-stat-value', value));
      card.append(make('span', 'boss-modal-stat-label', label));
      grid.append(card);
    });
    return grid;
  };

  const table = (headers, rows) => {
    const wrap = make('div', 'boss-table-wrap');
    const tbl = make('table', 'boss-table');
    const thead = make('thead');
    const headRow = make('tr');
    headers.forEach((header) => {
      const config = typeof header === 'object' ? header : { label: header };
      headRow.append(make('th', config.numeric ? 'num' : '', config.label));
    });
    thead.append(headRow);
    const tbody = make('tbody');
    rows.forEach((cells) => {
      const tr = make('tr');
      cells.forEach((cell) => {
        const td = make('td', cell.className || '');
        if (cell.node) td.append(cell.node);
        else td.textContent = cell.value;
        tr.append(td);
      });
      tbody.append(tr);
    });
    tbl.append(thead, tbody);
    wrap.append(tbl);
    return wrap;
  };

  const sectionHead = (title, note) => {
    const head = make('div', 'boss-modal-section-head');
    head.append(make('h3', '', title));
    if (note) head.append(make('span', 'boss-modal-section-note', note));
    return head;
  };

  const renderBoss = (boss) => {
    modalBody.replaceChildren();

    const hero = make('div', 'boss-modal-hero');
    const art = make('div', 'boss-modal-art');
    if (boss.render) {
      const img = make('img');
      img.src = boss.render;
      img.alt = boss.name + ' figurine render';
      img.decoding = 'async';
      img.addEventListener('error', () => art.replaceChildren(artFallback(boss.name, 'Render unavailable')));
      art.append(img);
      art.append(make('span', 'boss-modal-art-tag', '3D render'));
    } else {
      art.append(artFallback(boss.name, 'No render yet'));
    }

    const info = make('div', 'boss-modal-info');
    const kickerParts = [];
    if (boss.raid) kickerParts.push(boss.raid);
    if (boss.bossOrder && boss.bossCount) kickerParts.push('Boss ' + boss.bossOrder + '/' + boss.bossCount);
    if (boss.players) kickerParts.push(boss.players + '-player raid');
    info.append(make('div', 'boss-modal-kicker', kickerParts.join(' · ')));
    const title = make('h2', 'boss-modal-title', boss.name);
    title.id = 'boss-modal-title';
    info.append(title);
    if (boss.summary) info.append(make('p', 'boss-modal-summary', boss.summary));
    if (boss.url) info.append(externalLink(boss.url, 'Open on WoW Forever Progress ↗', 'boss-modal-link'));
    hero.append(art, info);
    modalBody.append(hero);

    if (boss.stats && boss.stats.length) modalBody.append(statGrid(boss.stats));

    if (boss.firsts && boss.firsts.length) {
      const section = make('section', 'boss-modal-section');
      section.append(sectionHead('Race to first kill', 'World, EU, US and Turkey'));
      const firsts = make('div', 'boss-firsts');
      boss.firsts.forEach((first) => {
        const card = make('div', 'boss-first');
        card.append(make('span', 'boss-first-label', first.label));
        if (first.pending) card.append(make('span', 'boss-first-guild pending', 'Not yet'));
        else if (first.guildUrl) card.append(externalLink(first.guildUrl, first.guild, 'boss-first-guild'));
        else card.append(make('span', 'boss-first-guild', first.guild || '—'));
        if (first.detail) card.append(make('span', 'boss-first-detail', first.detail));
        firsts.append(card);
      });
      section.append(firsts);
      modalBody.append(section);
    }

    const killsSection = make('section', 'boss-modal-section');
    killsSection.append(sectionHead('First 10 guilds that killed it', 'Earliest recorded first kills'));
    if (boss.firstKills && boss.firstKills.length) {
      killsSection.append(table(
        ['#', 'Guild', 'Region', 'First kill', { label: 'Pulls', numeric: true }, { label: 'Kill time', numeric: true }, 'Log'],
        boss.firstKills.map((kill) => [
          { value: String(kill.rank), className: 'rank' },
          { node: kill.guildUrl ? externalLink(kill.guildUrl, kill.guild) : make('span', '', kill.guild) },
          { node: make('span', 'boss-region', kill.region || '—') },
          { value: kill.date },
          { value: kill.pull || '—', className: 'num' },
          { value: kill.length || '—', className: 'num' },
          { node: kill.log ? externalLink(kill.log, 'WCL') : make('span', '', '—') },
        ])
      ));
    } else {
      killsSection.append(make('p', 'boss-note', 'No guild kills recorded yet.'));
    }
    modalBody.append(killsSection);

    const lootSection = make('section', 'boss-modal-section');
    lootSection.append(sectionHead('Boss loot', boss.loot && boss.loot.length ? boss.loot.length + (boss.loot.length === 1 ? ' item' : ' items') : ''));
    if (boss.loot && boss.loot.length) {
      const lootGrid = make('div', 'boss-loot');
      boss.loot.forEach((item) => {
        const node = item.url ? externalLink(item.url, null, 'boss-loot-item') : make('div', 'boss-loot-item');
        node.title = [item.quality, item.slot].filter(Boolean).join(' · ');
        if (item.icon) {
          const icon = make('img');
          icon.src = item.icon;
          icon.alt = '';
          icon.width = 28;
          icon.height = 28;
          icon.loading = 'lazy';
          icon.decoding = 'async';
          icon.addEventListener('error', () => icon.remove());
          node.append(icon);
        }
        const textWrap = make('div', 'boss-loot-text');
        const name = make('span', 'boss-loot-name', item.name);
        const color = safeColor(item.color);
        if (color) name.style.color = color;
        textWrap.append(name);
        textWrap.append(make('span', 'boss-loot-slot', [item.slot, item.quality].filter(Boolean).join(' · ')));
        node.append(textWrap);
        lootGrid.append(node);
      });
      lootSection.append(lootGrid);
    } else {
      lootSection.append(make('p', 'boss-note', boss.lootNote || 'No loot list yet.'));
    }
    modalBody.append(lootSection);

    const intel = boss.intelligence;
    if (intel) {
      const section = make('section', 'boss-modal-section');
      section.append(sectionHead('Boss intelligence', 'Warcraft Logs' + (intel.kills ? ' · ' + intel.kills + ' kills' : '')));
      if (intel.stats && intel.stats.length) section.append(statGrid(intel.stats, 'boss-modal-intel-stats'));
      if (intel.firstKillSeen) {
        const seen = make('p', 'boss-intel-seen');
        seen.append('First kill seen in logs: ');
        seen.append(make('strong', '', intel.firstKillSeen));
        seen.append('. Tracker-observed from uploaded Warcraft Logs reports.');
        section.append(seen);
      }
      if (intel.deaths && intel.deaths.length) {
        const heading = make('h4', '', 'Deaths during successful kills');
        const deathsTable = table(
          ['Killing blow', { label: 'Deaths', numeric: true }, { label: 'Kills with it', numeric: true }],
          intel.deaths.map((row) => [
            { value: row.ability },
            { value: row.deaths, className: 'num' },
            { value: row.killsWithIt, className: 'num' },
          ])
        );
        section.append(heading, deathsTable);
      }
      if ((intel.dps && intel.dps.length) || (intel.healing && intel.healing.length)) {
        const details = make('details', 'boss-modal-details');
        details.append(make('summary', '', 'Spec performance in kills'));
        const detailsBody = make('div', 'boss-modal-details-body');
        const specGrid = make('div', 'boss-spec-grid' + ((intel.dps && intel.dps.length && intel.healing && intel.healing.length) ? '' : ' single'));
        if (intel.dps && intel.dps.length) {
          const card = make('div', 'boss-spec-card');
          card.append(make('h5', '', 'Damage per second (median)'));
          card.append(table(
            ['#', 'Spec', { label: 'Players', numeric: true }, { label: 'Median', numeric: true }, { label: 'P75', numeric: true }],
            intel.dps.map((row) => [
              { value: row.rank || '' },
              { value: row.spec },
              { value: row.players, className: 'num' },
              { value: row.median, className: 'num' },
              { value: row.p75, className: 'num' },
            ])
          ));
          specGrid.append(card);
        }
        if (intel.healing && intel.healing.length) {
          const card = make('div', 'boss-spec-card');
          card.append(make('h5', '', 'Healing per second (median)'));
          card.append(table(
            ['Spec', { label: 'Players', numeric: true }, { label: 'Median', numeric: true }, { label: 'P75', numeric: true }],
            intel.healing.map((row) => [
              { value: row.spec },
              { value: row.players, className: 'num' },
              { value: row.median, className: 'num' },
              { value: row.p75, className: 'num' },
            ])
          ));
          specGrid.append(card);
        }
        detailsBody.append(specGrid);
        detailsBody.append(make('p', 'boss-intel-kicker', 'Only specs with at least 20 players are shown; healers are not ranked.'));
        details.append(detailsBody);
        section.append(details);
      }
      modalBody.append(section);
    }

    const generated = data.generatedAt ? new Date(data.generatedAt) : null;
    const snapshot = generated && !Number.isNaN(generated.getTime())
      ? generated.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' })
      : '';
    modalBody.append(make(
      'p',
      'boss-modal-source',
      'Boss details, loot and kill race from WoW Forever Progress' + (snapshot ? ' · snapshot ' + snapshot : '') + '. Tracker-observed data from Warcraft Logs; item icons from WoW Forever renders.'
    ));
  };

  const openModal = (boss, trigger) => {
    lastFocus = trigger || document.activeElement;
    renderBoss(boss);
    modal.hidden = false;
    document.body.classList.add('boss-modal-open');
    modalBody.scrollTop = 0;
    dialog.focus({ preventScroll: true });
  };

  const closeModal = () => {
    if (modal.hidden) return;
    modal.hidden = true;
    document.body.classList.remove('boss-modal-open');
    if (lastFocus && typeof lastFocus.focus === 'function') lastFocus.focus({ preventScroll: true });
    lastFocus = null;
  };

  document.querySelectorAll('.boss-card[data-boss]').forEach((card) => {
    const boss = data.bosses[card.dataset.boss];
    if (boss && boss.render) {
      const art = card.querySelector('.boss-art');
      if (art && !art.querySelector('img')) {
        const img = make('img');
        img.src = boss.render;
        img.alt = boss.name + ' figurine render';
        img.loading = 'lazy';
        img.decoding = 'async';
        img.addEventListener('error', () => {
          img.replaceWith(artFallback(boss.name, 'Render unavailable'));
        }, { once: true });
        const fallback = art.querySelector('.boss-art-fallback');
        if (fallback) fallback.replaceWith(img);
        else art.prepend(img);
      }
    }
    const open = () => {
      if (boss) openModal(boss, card);
    };
    card.addEventListener('click', open);
    card.addEventListener('keydown', (event) => {
      if (event.key === 'Enter' || event.key === ' ') {
        event.preventDefault();
        open();
      }
    });
  });

  modal.querySelectorAll('[data-boss-close]').forEach((node) => node.addEventListener('click', closeModal));
  document.addEventListener('keydown', (event) => {
    if (modal.hidden) return;
    if (event.key === 'Escape') {
      event.preventDefault();
      closeModal();
      return;
    }
    if (event.key !== 'Tab') return;
    const focusables = Array.from(dialog.querySelectorAll('a[href], button:not([disabled]), summary, [tabindex]:not([tabindex="-1"])'))
      .filter((node) => node.getClientRects().length > 0);
    if (!focusables.length) return;
    const first = focusables[0];
    const last = focusables[focusables.length - 1];
    if (event.shiftKey && (document.activeElement === first || document.activeElement === dialog)) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault();
      first.focus();
    }
  });
})();

(() => {
  const updated = document.getElementById('last-updated');
  const modified = new Date(document.lastModified);
  if (!Number.isNaN(modified.getTime())) {
    updated.textContent = 'Last updated ' + modified.toLocaleString('en-GB', { dateStyle: 'medium', timeStyle: 'short' });
  }
})();
(() => {
  const tabs = Array.from(document.querySelectorAll('[role="tab"]'));
  if (!tabs.length) return;
  const panels = new Map(tabs.map((tab) => [tab.getAttribute('aria-controls'), document.getElementById(tab.getAttribute('aria-controls'))]));
  const rows = Array.from(document.querySelectorAll('button.raid-row[data-raid]'));
  const activate = (tab, { updateUrl = true } = {}) => {
    tabs.forEach((item) => {
      const selected = item === tab;
      item.setAttribute('aria-selected', String(selected));
      item.tabIndex = selected ? 0 : -1;
      const panel = panels.get(item.getAttribute('aria-controls'));
      if (panel) panel.hidden = !selected;
    });
    rows.forEach((row) => row.setAttribute('aria-pressed', String(row.dataset.raid === tab.getAttribute('aria-controls'))));
    if (updateUrl && history.replaceState) history.replaceState(null, '', '#' + tab.getAttribute('aria-controls'));
  };
  tabs.forEach((tab, index) => {
    tab.addEventListener('click', () => activate(tab));
    tab.addEventListener('keydown', (event) => {
      if (!['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) return;
      event.preventDefault();
      let next = index;
      if (event.key === 'ArrowRight') next = (index + 1) % tabs.length;
      if (event.key === 'ArrowLeft') next = (index - 1 + tabs.length) % tabs.length;
      if (event.key === 'Home') next = 0;
      if (event.key === 'End') next = tabs.length - 1;
      tabs[next].focus();
      activate(tabs[next]);
    });
  });
  rows.forEach((row) => row.addEventListener('click', () => {
    const tab = tabs.find((item) => item.getAttribute('aria-controls') === row.dataset.raid);
    if (!tab) return;
    activate(tab);
    const panel = panels.get(row.dataset.raid);
    if (panel) panel.focus({ preventScroll: true });
  }));
  const hash = location.hash.slice(1);
  const initial = tabs.find((tab) => tab.getAttribute('aria-controls') === hash);
  if (initial) {
    activate(initial, { updateUrl: false });
    const panel = panels.get(hash);
    if (panel) requestAnimationFrame(() => panel.scrollIntoView({ block: 'start' }));
  }
})();
