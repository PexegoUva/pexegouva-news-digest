(() => {
  'use strict';

  const root = document.querySelector('[data-mmo-desk]');
  if (!root) return;

  const dataEl = root.querySelector('#mmo-events-data');
  let rawEvents = [];
  try {
    rawEvents = JSON.parse(dataEl ? dataEl.textContent : '[]');
  } catch (error) {
    rawEvents = [];
  }
  if (!Array.isArray(rawEvents)) rawEvents = [];

  const KIND_LABEL = { patch: 'Patch', event: 'Event', launch: 'Launch', deadline: 'Deadline', industry: 'Industry' };
  const STATUS_LABEL = { next: 'Next up', pending: 'Pending', done: 'Done' };
  const MONTH_ABBR = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  const MONTH_FULL = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  const WEEKDAYS = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
  const GAME_ALIASES = { 'World of Warcraft: Forever': 'WoW: Forever' };
  const SHORT_TITLE = {
    'Membership Weekend ends': 'Membership ends',
    'Inter-server Castle Siege': 'Inter-server siege',
    'Royal Crystal purchases stop': 'Crystal stop',
    'Transition maintenance': 'Transition maint.',
    'Opt-out reversal deadline': 'Opt-out deadline',
    'Store and exchange close': 'Store closes',
    'NA servers sunset': 'NA sunset',
    'Winterhold Preview': 'Winterhold preview',
    'Evercold early access': 'Evercold EA',
    'Class System beta ends': 'Beta ends',
    'No Rest Hotfix 2': 'Hotfix 2'
  };

  const pad = (value) => String(value).padStart(2, '0');
  const parseISO = (iso) => {
    const [year, month, day] = String(iso).split('-').map(Number);
    return new Date(Date.UTC(year, month - 1, day));
  };
  const isoFromUTC = (date) => `${date.getUTCFullYear()}-${pad(date.getUTCMonth() + 1)}-${pad(date.getUTCDate())}`;
  const localISO = (date) => `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`;
  const addDaysISO = (iso, amount) => {
    const date = parseISO(iso);
    date.setUTCDate(date.getUTCDate() + amount);
    return isoFromUTC(date);
  };
  const formatDay = (iso) => {
    const date = parseISO(iso);
    return `${WEEKDAYS[date.getUTCDay()]} ${date.getUTCDate()} ${MONTH_ABBR[date.getUTCMonth()]}`;
  };
  const formatShort = (iso) => {
    const date = parseISO(iso);
    return `${MONTH_ABBR[date.getUTCMonth()]} ${date.getUTCDate()}`;
  };
  const formatRange = (startIso, endIso) => {
    const start = parseISO(startIso);
    const end = parseISO(endIso);
    if (startIso === endIso) return formatShort(startIso);
    if (start.getUTCMonth() === end.getUTCMonth() && start.getUTCFullYear() === end.getUTCFullYear()) {
      return `${start.getUTCDate()}–${end.getUTCDate()} ${MONTH_ABBR[start.getUTCMonth()]}`;
    }
    if (start.getUTCFullYear() === end.getUTCFullYear()) {
      return `${start.getUTCDate()} ${MONTH_ABBR[start.getUTCMonth()]}–${end.getUTCDate()} ${MONTH_ABBR[end.getUTCMonth()]}`;
    }
    return `${start.getUTCDate()} ${MONTH_ABBR[start.getUTCMonth()]} ${start.getUTCFullYear()}–${end.getUTCDate()} ${MONTH_ABBR[end.getUTCMonth()]} ${end.getUTCFullYear()}`;
  };
  const esc = (value) => String(value == null ? '' : value).replace(/[&<>"']/g, (char) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  }[char]));

  const todayISO = localISO(new Date());
  const events = rawEvents
    .filter((event) => event && typeof event.start === 'string' && event.start)
    .map((event) => ({ ...event, end: event.end || event.start }))
    .sort((a, b) => a.start.localeCompare(b.start));
  const upcoming = events.filter((event) => event.end >= todayISO);
  const markMap = new Map();
  root.querySelectorAll('#mmo-agenda .mmo-event').forEach((node) => {
    const game = node.dataset.game;
    if (game && !markMap.has(game)) {
      const mark = node.querySelector('.mmo-game-mark');
      markMap.set(game, mark ? mark.innerHTML : '');
    }
  });

  const input = root.querySelector('#mmo-event-search');
  const board = root.querySelector('[data-mmo-board]');
  const resultLine = root.querySelector('#mmo-result-line');
  const agendaEmpty = root.querySelector('#mmo-agenda-empty');
  const chips = Array.from(root.querySelectorAll('[data-mmo-filter]'));
  let activeFilter = 'all';
  let query = '';
  let activeView = 'agenda';
  let calMonth = '';
  let calSelectedDay = '';

  const matchesFilter = (event, filter, search) => {
    if (search) {
      const haystack = `${event.game} ${event.event} ${event.state} ${KIND_LABEL[event.kind] || ''}`.toLowerCase();
      if (!haystack.includes(search.toLowerCase())) return false;
    }
    if (filter === 'all') return true;
    if (filter === 'week') return event.start <= addDaysISO(todayISO, 6);
    if (filter === 'month') return event.start <= addDaysISO(todayISO, 29);
    return event.kind === filter;
  };

  const visibleFor = (filter = activeFilter, search = query) => upcoming.filter((event) => matchesFilter(event, filter, search));

  const renderPulseCards = () => {
    const container = root.querySelector('#mmo-pulse-cards');
    if (!container) return;
    if (!upcoming.length) {
      container.innerHTML = '<div class="mmo-pulse-card mmo-pulse-empty-card"><span class="mmo-pulse-label">MMO pulse</span><p>No upcoming dated entries from today.</p></div>';
      return;
    }
    const activeToday = upcoming.filter((event) => event.start <= todayISO && todayISO <= event.end);
    let anchor;
    let nextEvents;
    let nextLabel;
    if (activeToday.length) {
      anchor = todayISO;
      nextEvents = activeToday;
      nextLabel = 'Today';
    } else {
      anchor = upcoming[0].start;
      nextEvents = upcoming.filter((event) => event.start === anchor);
      nextLabel = 'Next up';
    }
    const nextItems = nextEvents.slice(0, 3).map((event) => (
      `<li><span class="mmo-dot mmo-dot-${esc(event.kind)}"></span><div>` +
      `<strong>${esc(event.game)} · ${esc(event.event)}</strong><span>${esc(event.state)}</span></div></li>`
    )).join('') + (nextEvents.length > 3 ? `<li class="mmo-next-more">+${nextEvents.length - 3} more on this day</li>` : '');
    const nextCard = (
      '<article class="mmo-pulse-card mmo-pulse-featured">' +
      `<div class="mmo-pulse-head"><span class="mmo-pulse-label">${nextLabel}</span>` +
      `<span class="mmo-date-pill">${esc(formatDay(anchor))} · ${nextEvents.length} ${nextEvents.length === 1 ? 'event' : 'events'}</span></div>` +
      `<ul class="mmo-next-list">${nextItems}</ul></article>`
    );

    const weekEnd = addDaysISO(todayISO, 6);
    const weekEvents = upcoming.filter((event) => event.start <= weekEnd);
    const weekGames = new Set(weekEvents.map((event) => event.game)).size;
    const strip = [];
    for (let offset = 0; offset < 7; offset += 1) {
      const day = addDaysISO(todayISO, offset);
      const count = upcoming.filter((event) => event.start <= day && day <= event.end).length;
      const classes = ['mmo-week-day'];
      if (offset === 0) classes.push('is-next');
      if (count) classes.push('has');
      strip.push(
        `<div class="${classes.join(' ')}" aria-label="${esc(formatDay(day))}: ${count} ${count === 1 ? 'event' : 'events'}">` +
        `<span>${WEEKDAYS[parseISO(day).getUTCDay()]}</span><span>${count || '·'}</span></div>`
      );
    }
    const nextAfter = upcoming.find((event) => event.start > todayISO);
    const nextAfterText = nextAfter
      ? `Next after today: ${esc(nextAfter.game)} · ${esc(nextAfter.event)} on ${WEEKDAYS[parseISO(nextAfter.start).getUTCDay()]} ${parseISO(nextAfter.start).getUTCDate()}.`
      : 'No later date in this window.';
    const weekCard = (
      '<article class="mmo-pulse-card">' +
      `<div class="mmo-pulse-head"><span class="mmo-pulse-label">This week</span><span class="mmo-date-pill">${esc(formatRange(todayISO, weekEnd))}</span></div>` +
      `<div class="mmo-pulse-big"><strong>${weekEvents.length}</strong><span>${weekEvents.length === 1 ? 'event' : 'events'} across ${weekGames} ${weekGames === 1 ? 'game' : 'games'}</span></div>` +
      `<div class="mmo-week-strip">${strip.join('')}</div>` +
      `<p class="mmo-pulse-note">${nextAfterText}</p></article>`
    );

    const monthCounts = new Map();
    upcoming.forEach((event) => {
      const date = parseISO(event.start);
      const key = `${date.getUTCFullYear()}-${pad(date.getUTCMonth() + 1)}`;
      monthCounts.set(key, (monthCounts.get(key) || 0) + 1);
    });
    const monthEntries = Array.from(monthCounts.entries());
    const maxCount = Math.max(...monthEntries.map(([, count]) => count));
    const bars = monthEntries.map(([, count]) => (
      `<span class="mmo-window-bar" style="height:${Math.max(10, Math.round(count / maxCount * 100))}%"></span>`
    )).join('');
    const legend = monthEntries.map(([key, count]) => {
      const month = Number(key.split('-')[1]);
      return `<span><strong>${count}</strong> ${MONTH_ABBR[month - 1]}</span>`;
    }).join('');
    const busiest = monthEntries.reduce((best, item) => (item[1] > best[1] ? item : best), monthEntries[0]);
    const [busiestYear, busiestMonth] = busiest[0].split('-').map(Number);
    const windowCard = (
      '<article class="mmo-pulse-card">' +
      `<div class="mmo-pulse-head"><span class="mmo-pulse-label">Window at a glance</span><span class="mmo-date-pill">${upcoming.length} upcoming</span></div>` +
      `<div class="mmo-window-chart" style="grid-template-columns:repeat(${monthEntries.length}, minmax(0, 1fr))" aria-hidden="true">${bars}</div>` +
      `<div class="mmo-window-legend">${legend}</div>` +
      `<p class="mmo-pulse-note">${MONTH_FULL[busiestMonth - 1]} ${busiestYear} is the busiest month: ${busiest[1]} ${busiest[1] === 1 ? 'entry' : 'entries'}.</p></article>`
    );

    container.innerHTML = nextCard + weekCard + windowCard;
  };

  const updateChips = () => {
    chips.forEach((chip) => {
      const key = chip.dataset.mmoFilter;
      chip.setAttribute('aria-pressed', key === activeFilter ? 'true' : 'false');
      const countEl = chip.querySelector('.count');
      if (countEl) countEl.textContent = String(visibleFor(key, query).length);
    });
  };

  const updateResultLine = () => {
    if (!resultLine) return;
    const matched = visibleFor();
    const queryHtml = query ? ` matching “${esc(query)}”` : '';
    resultLine.innerHTML = (
      `<span><strong>${matched.length}</strong> of ${upcoming.length} upcoming ${upcoming.length === 1 ? 'entry' : 'entries'}${queryHtml}</span>` +
      `<span>Counting from ${esc(formatDay(todayISO))}</span>`
    );
  };

  const applyAgendaFilter = () => {
    if (!agendaEmpty) return;
    const rows = Array.from(root.querySelectorAll('#mmo-agenda .mmo-event'));
    rows.forEach((row) => {
      const event = {
        start: row.dataset.start || '',
        end: row.dataset.end || row.dataset.start || '',
        kind: row.dataset.kind || '',
        game: row.dataset.game || '',
        event: row.dataset.title || '',
        state: row.dataset.state || ''
      };
      const visible = event.end >= todayISO && matchesFilter(event, activeFilter, query);
      row.hidden = !visible;
    });
    root.querySelectorAll('#mmo-agenda .mmo-day').forEach((day) => {
      const hasVisible = Array.from(day.querySelectorAll('.mmo-event')).some((row) => !row.hidden);
      day.hidden = !hasVisible;
      day.classList.remove('is-next');
    });
    root.querySelectorAll('#mmo-agenda .mmo-month').forEach((month) => {
      const visibleDays = Array.from(month.querySelectorAll('.mmo-day')).filter((day) => !day.hidden);
      month.hidden = !visibleDays.length;
      const visibleCount = visibleDays.reduce((total, day) => total + Array.from(day.querySelectorAll('.mmo-event')).filter((row) => !row.hidden).length, 0);
      const countEl = month.querySelector('.mmo-month-head span');
      if (countEl) countEl.textContent = `${visibleCount} ${visibleCount === 1 ? 'entry' : 'entries'}`;
    });
    const firstDay = root.querySelector('#mmo-agenda .mmo-day:not([hidden])');
    if (firstDay) firstDay.classList.add('is-next');
    const matched = visibleFor();
    agendaEmpty.hidden = matched.length !== 0;
    const clearEmpty = root.querySelector('#mmo-empty-clear');
    if (clearEmpty) clearEmpty.hidden = !upcoming.length;
  };

  const clearEmpty = root.querySelector('#mmo-empty-clear');
  if (clearEmpty) {
    clearEmpty.addEventListener('click', () => {
      activeFilter = 'all';
      query = '';
      if (input) input.value = '';
      refresh();
      if (input) input.focus();
    });
  }

  const eventsOnDay = (day) => {
    if (day < todayISO) return [];
    return visibleFor().filter((event) => event.start <= day && day <= event.end);
  };

  const renderEventSide = (event) => {
    const mark = markMap.get(event.game) || '';
    const range = event.end !== event.start ? `<span class="mmo-range-tag">${esc(formatRange(event.start, event.end))}</span>` : '';
    return (
      `<li><div class="mmo-event-top"><span class="mmo-game-chip">` +
      `${mark ? `<span class="mmo-game-mark" aria-hidden="true">${mark}</span>` : ''}${esc(event.game)}</span>` +
      `<span class="mmo-kind-tag mmo-kind-${esc(event.kind)}"><span class="mmo-kind-dot"></span>${esc(KIND_LABEL[event.kind] || event.kind)}</span>` +
      `<span class="mmo-status-tag mmo-status-${esc(event.status)}">${esc(STATUS_LABEL[event.status] || event.status)}</span>${range}</div>` +
      `<h4 class="mmo-event-title">${esc(event.event)}</h4>` +
      `<p class="mmo-event-state">${esc(event.state)}</p></li>`
    );
  };

  const defaultDayForMonth = (monthKey) => {
    if (monthKey === todayISO.slice(0, 7) && eventsOnDay(todayISO).length) return todayISO;
    const inMonth = visibleFor()
      .filter((event) => event.start.slice(0, 7) === monthKey && event.end >= todayISO)
      .sort((a, b) => a.start.localeCompare(b.start));
    if (inMonth.length) {
      const startOk = inMonth[0].start >= todayISO ? inMonth[0].start : todayISO;
      return startOk.slice(0, 7) === monthKey ? startOk : `${monthKey}-01`;
    }
    return monthKey === todayISO.slice(0, 7) ? todayISO : `${monthKey}-01`;
  };

  const renderCalendar = () => {
    const monthsWrap = root.querySelector('#mmo-cal-months');
    const grid = root.querySelector('#mmo-cal-grid');
    const sideTitle = root.querySelector('#mmo-cal-side-title');
    const sideList = root.querySelector('#mmo-cal-side-list');
    if (!monthsWrap || !grid || !sideTitle || !sideList) return;

    let baseMonths = Array.from(new Set(upcoming.map((event) => event.start.slice(0, 7)))).sort();
    if (!baseMonths.length) baseMonths = [todayISO.slice(0, 7)];
    if (!baseMonths.includes(calMonth)) {
      calMonth = baseMonths.includes(todayISO.slice(0, 7)) ? todayISO.slice(0, 7) : baseMonths[0];
    }
    if (!calSelectedDay || calSelectedDay.slice(0, 7) !== calMonth) {
      calSelectedDay = defaultDayForMonth(calMonth);
    }

    monthsWrap.innerHTML = baseMonths.map((key) => {
      const [year, month] = key.split('-').map(Number);
      return `<button type="button" data-mmo-month="${key}" aria-pressed="${key === calMonth ? 'true' : 'false'}">${MONTH_ABBR[month - 1]} ${year}</button>`;
    }).join('');
    monthsWrap.querySelectorAll('button').forEach((button) => {
      button.addEventListener('click', () => {
        calMonth = button.dataset.mmoMonth;
        calSelectedDay = defaultDayForMonth(calMonth);
        renderCalendar();
      });
    });

    const [year, month] = calMonth.split('-').map(Number);
    const first = new Date(Date.UTC(year, month - 1, 1));
    const daysInMonth = new Date(Date.UTC(year, month, 0)).getUTCDate();
    const startWeekday = (first.getUTCDay() + 6) % 7;
    const cells = [];
    for (let i = 0; i < startWeekday; i += 1) cells.push('<div class="mmo-cal-cell is-empty" aria-hidden="true"></div>');
    for (let day = 1; day <= daysInMonth; day += 1) {
      const key = `${year}-${pad(month)}-${pad(day)}`;
      const dayEvents = eventsOnDay(key);
      const isPast = key < todayISO;
      const isNext = key === todayISO;
      const isSelected = key === calSelectedDay;
      const visible = dayEvents.slice(0, 2);
      const more = dayEvents.length - visible.length;
      const classes = ['mmo-cal-cell'];
      if (dayEvents.length) classes.push('has-events');
      if (isNext) classes.push('is-next');
      if (isSelected) classes.push('is-selected');
      if (isPast) classes.push('is-past');
      cells.push(
        `<button type="button" class="${classes.join(' ')}" data-mmo-day="${key}" aria-label="${esc(formatDay(key))} · ${dayEvents.length} ${dayEvents.length === 1 ? 'event' : 'events'}"${isSelected ? ' aria-current="date"' : ''}>` +
        `<span class="mmo-cal-daynum">${day}</span>` +
        visible.map((event) => (
          `<span class="mmo-cal-pill mmo-kind-${esc(event.kind)}"><span class="mmo-pill-dot mmo-dot-${esc(event.kind)}"></span>${esc(SHORT_TITLE[event.event] || event.event)}</span>`
        )).join('') +
        (more > 0 ? `<span class="mmo-cal-more">+${more} more</span>` : '') +
        '</button>'
      );
    }
    const weekdayCells = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].map((name) => `<div class="mmo-cal-wd">${name}</div>`).join('');
    grid.innerHTML = weekdayCells + cells.join('');
    grid.querySelectorAll('.mmo-cal-cell[data-mmo-day]').forEach((cell) => {
      cell.addEventListener('click', () => {
        calSelectedDay = cell.dataset.mmoDay;
        renderCalendar();
      });
    });

    const sideEvents = eventsOnDay(calSelectedDay).sort((a, b) => a.status.localeCompare(b.status));
    sideTitle.textContent = `${formatDay(calSelectedDay)} · ${sideEvents.length} ${sideEvents.length === 1 ? 'event' : 'events'}`;
    sideList.innerHTML = sideEvents.length
      ? sideEvents.map(renderEventSide).join('')
      : '<li class="mmo-cal-side-empty">No events on this day with the current filter.</li>';
  };

  const updateGameNext = () => {
    root.querySelectorAll('.mmo-game-row').forEach((row) => {
      const name = row.dataset.gameCard || '';
      const target = row.querySelector('[data-game-next]');
      if (!target) return;
      let candidates;
      if (name === 'Industry watch') {
        candidates = upcoming.filter((event) => event.kind === 'industry');
      } else {
        const key = GAME_ALIASES[name] || name;
        candidates = upcoming.filter((event) => event.game === key);
      }
      const next = candidates[0];
      if (!next) {
        target.classList.add('is-empty');
        target.innerHTML = '<span>Watch</span><time>No dated event</time>';
        return;
      }
      target.classList.remove('is-empty');
      if (next.start <= todayISO && todayISO <= next.end) {
        const until = next.end === todayISO ? 'Today' : `Until ${formatShort(next.end)}`;
        target.innerHTML = `<span>Now</span><time datetime="${esc(next.start)}">${esc(next.event)} · ${esc(until)}</time>`;
      } else {
        target.innerHTML = `<span>Next</span><time datetime="${esc(next.start)}">${esc(formatShort(next.start))} · ${esc(next.event)}</time>`;
      }
    });
  };

  const updateBoardSummary = () => {
    const summary = root.querySelector('#mmo-board-summary');
    if (!summary) return;
    const games = new Set(upcoming.map((event) => event.game)).size;
    summary.textContent = `${upcoming.length} upcoming ${upcoming.length === 1 ? 'entry' : 'entries'} across ${games} ${games === 1 ? 'game' : 'games'} · dates shown in CET unless the source gives another zone`;
  };

  const refresh = () => {
    updateChips();
    applyAgendaFilter();
    renderCalendar();
    updateResultLine();
  };

  chips.forEach((chip) => {
    chip.addEventListener('click', () => {
      activeFilter = chip.dataset.mmoFilter || 'all';
      refresh();
    });
  });

  if (input) {
    input.addEventListener('input', () => {
      query = input.value.trim();
      refresh();
    });
    input.addEventListener('search', () => {
      query = input.value.trim();
      refresh();
    });
    input.addEventListener('keydown', (event) => {
      if (event.key === 'Escape') {
        input.value = '';
        query = '';
        refresh();
        input.blur();
      }
    });
    document.addEventListener('keydown', (event) => {
      if (event.key !== '/' || event.metaKey || event.ctrlKey || event.altKey) return;
      const active = document.activeElement;
      if (active && (active.matches('input, textarea, select') || active.isContentEditable)) return;
      event.preventDefault();
      input.focus();
      input.select();
    });
  }

  root.querySelectorAll('[data-mmo-view]').forEach((button) => {
    button.addEventListener('click', () => {
      activeView = button.dataset.mmoView || 'agenda';
      root.querySelectorAll('[data-mmo-view]').forEach((tab) => {
        tab.setAttribute('aria-selected', tab === button ? 'true' : 'false');
      });
      root.querySelectorAll('.mmo-view').forEach((view) => {
        view.hidden = view.id !== `mmo-view-${activeView}`;
      });
      board.classList.toggle('is-games', activeView === 'games');
      if (activeView === 'calendar') renderCalendar();
    });
  });

  renderPulseCards();
  updateBoardSummary();
  updateGameNext();
  refresh();
})();
