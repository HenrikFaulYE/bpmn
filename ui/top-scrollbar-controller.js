(function installBpmnTopScrollbars(global) {
  'use strict';

  var CONTROLLER_VERSION = 'bpmn-top-scroll/1.0';
  var CANDIDATE_SELECTOR = [
    '[data-horizontal-scroll]',
    '.table-wrap',
    '.intel-table-wrap',
    '.bpmn-svg-wrap',
    '.tl-steps',
    '.payload-variants',
    '.panel > .body',
    '.modal .content',
    '.drawer-body',
    '.payload-detail',
    '.payload-list',
    '.guide-toc',
    '.scroll',
    'pre'
  ].join(',');
  var registry = new Map();
  var scheduled = false;
  var idCounter = 0;

  function injectStyle() {
    if (document.getElementById('bpmnTopScrollbarStyle')) return;
    var style = document.createElement('style');
    style.id = 'bpmnTopScrollbarStyle';
    style.textContent = [
      '.bpmn-top-scroll{display:block;width:100%;height:14px;min-height:14px;overflow-x:auto;overflow-y:hidden;background:linear-gradient(180deg,var(--surface-secondary,#f8fafc),var(--surface-primary,#fff));border-bottom:1px solid var(--border-subtle,#e2e8f0);scrollbar-color:var(--border-strong,#94a3b8) transparent;scrollbar-width:thin;overscroll-behavior-x:contain}',
      '.bpmn-top-scroll[hidden]{display:none!important}',
      '.bpmn-top-scroll:focus-visible{outline:2px solid var(--action-primary,#1d4ed8);outline-offset:-2px}',
      '.bpmn-top-scroll-track{height:1px;pointer-events:none}',
      '.bpmn-top-scroll-target::-webkit-scrollbar:horizontal{height:0!important}',
      '.bpmn-top-scroll::-webkit-scrollbar{height:10px}',
      '.bpmn-top-scroll::-webkit-scrollbar-track{background:transparent}',
      '.bpmn-top-scroll::-webkit-scrollbar-thumb{background:var(--border-strong,#94a3b8);border:2px solid transparent;border-radius:99px;background-clip:padding-box}',
      '@media (forced-colors:active){.bpmn-top-scroll{border:1px solid CanvasText}}'
    ].join('');
    document.head.appendChild(style);
  }

  function visible(element) {
    return !!(element && element.isConnected && element.getClientRects().length);
  }

  function labelFor(target) {
    var explicit = target.getAttribute('aria-label') || target.getAttribute('data-scroll-label');
    if (explicit) return explicit + ' – vízszintes görgetés';
    var panel = target.closest('section,article,.panel,.surface');
    var heading = panel && panel.querySelector('h1,h2,h3,h4,[role="heading"]');
    var name = heading ? String(heading.textContent || '').trim() : '';
    return (name || 'Tartalom') + ' – felső vízszintes görgetősáv';
  }

  function refreshEntry(entry) {
    var target = entry.target;
    if (!target.isConnected || !entry.bar.isConnected) {
      if (entry.observer) entry.observer.disconnect();
      registry.delete(target);
      return;
    }
    var width = Math.max(target.scrollWidth || 0, target.clientWidth || 0);
    var range = Math.max(0, width - (target.clientWidth || 0));
    var enabled = visible(target) && range > 1;
    entry.track.style.width = Math.max(1, width) + 'px';
    entry.bar.hidden = !enabled;
    entry.bar.tabIndex = enabled ? 0 : -1;
    entry.bar.setAttribute('aria-valuemax', String(Math.round(range)));
    entry.bar.setAttribute('aria-valuenow', String(Math.round(target.scrollLeft || 0)));
    entry.bar.setAttribute('aria-disabled', enabled ? 'false' : 'true');
    if (enabled && Math.abs(entry.bar.scrollLeft - target.scrollLeft) > 1) {
      entry.locked = true;
      entry.bar.scrollLeft = target.scrollLeft;
      entry.locked = false;
    }
  }

  function bind(target) {
    if (!target || registry.has(target) || target.closest('.bpmn-top-scroll')) return;
    var parent = target.parentNode;
    if (!parent) return;
    var id = target.id || ('bpmnHorizontalViewport' + (++idCounter));
    if (!target.id) target.id = id;
    var bar = document.createElement('div');
    var track = document.createElement('div');
    bar.className = 'bpmn-top-scroll';
    track.className = 'bpmn-top-scroll-track';
    bar.appendChild(track);
    bar.setAttribute('role', 'scrollbar');
    bar.setAttribute('aria-orientation', 'horizontal');
    bar.setAttribute('aria-controls', id);
    bar.setAttribute('aria-valuemin', '0');
    bar.setAttribute('aria-label', labelFor(target));
    target.classList.add('bpmn-top-scroll-target');
    parent.insertBefore(bar, target);
    var entry = { target: target, bar: bar, track: track, locked: false, observer: null };
    registry.set(target, entry);
    bar.addEventListener('scroll', function () {
      if (entry.locked) return;
      entry.locked = true;
      target.scrollLeft = bar.scrollLeft;
      entry.locked = false;
      bar.setAttribute('aria-valuenow', String(Math.round(bar.scrollLeft)));
    }, { passive: true });
    target.addEventListener('scroll', function () {
      if (entry.locked) return;
      entry.locked = true;
      bar.scrollLeft = target.scrollLeft;
      entry.locked = false;
      bar.setAttribute('aria-valuenow', String(Math.round(target.scrollLeft)));
    }, { passive: true });
    bar.addEventListener('keydown', function (event) {
      var page = Math.max(80, Math.round(target.clientWidth * 0.8));
      var next = null;
      if (event.key === 'ArrowLeft') next = bar.scrollLeft - 40;
      if (event.key === 'ArrowRight') next = bar.scrollLeft + 40;
      if (event.key === 'PageUp') next = bar.scrollLeft - page;
      if (event.key === 'PageDown') next = bar.scrollLeft + page;
      if (event.key === 'Home') next = 0;
      if (event.key === 'End') next = target.scrollWidth;
      if (next === null) return;
      event.preventDefault();
      bar.scrollLeft = next;
    });
    if (typeof ResizeObserver === 'function') {
      entry.observer = new ResizeObserver(function () { scheduleRefresh(); });
      entry.observer.observe(target);
      if (target.firstElementChild) entry.observer.observe(target.firstElementChild);
    }
    refreshEntry(entry);
  }

  function scan(root) {
    var scope = root && root.querySelectorAll ? root : document;
    if (scope.matches && scope.matches(CANDIDATE_SELECTOR)) bind(scope);
    scope.querySelectorAll(CANDIDATE_SELECTOR).forEach(bind);
  }

  function refresh(root) {
    injectStyle();
    scan(root || document);
    registry.forEach(refreshEntry);
  }

  function scheduleRefresh(root) {
    if (scheduled) return;
    scheduled = true;
    requestAnimationFrame(function () {
      scheduled = false;
      refresh(root || document);
    });
  }

  injectStyle();
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () { refresh(document); }, { once: true });
  } else {
    refresh(document);
  }
  new MutationObserver(function () { scheduleRefresh(document); }).observe(document.documentElement, {
    childList: true,
    subtree: true
  });
  global.addEventListener('resize', function () { scheduleRefresh(document); }, { passive: true });
  global.BpmnTopScroll = Object.freeze({ version: CONTROLLER_VERSION, refresh: refresh });
})(window);
