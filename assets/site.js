/* Research Notes: small enhancements on top of plain HTML pages. */
(function(){
  'use strict';
  var root = document.documentElement;
  var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---- old #hash links (from the previous single-page site) ---- */
  var h = location.hash.slice(1);
  if(h){
    var parts = h.split('/');
    var target = null;
    if(parts[0] === 'post' && parts[1]) target = '/posts/' + parts[1] + '/';
    else if(parts[0] === 'archive') target = '/archive/';
    else if(parts[0] === 'about') target = '/about/';
    else if(parts[0] === 'home') target = '/';
    if(target && target !== location.pathname){ location.replace(target); return; }
  }

  /* ---- theme toggle ---- */
  var toggle = document.getElementById('theme-toggle');
  function effectiveTheme(){
    var t = root.getAttribute('data-theme');
    if(t) return t;
    return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  }
  function labelToggle(){
    if(toggle) toggle.setAttribute('aria-checked', effectiveTheme() === 'dark' ? 'true' : 'false');
  }
  if(toggle){
    labelToggle();
    toggle.addEventListener('click', function(){
      var next = effectiveTheme() === 'dark' ? 'light' : 'dark';
      root.setAttribute('data-theme', next);
      try{ localStorage.setItem('theme', next); }catch(e){}
      labelToggle();
    });
  }

  /* ---- sliding pill under the active tab (nav) ---- */
  function placePill(container, pill, el, animate){
    if(!container || !pill || !el) return;
    if(!animate) pill.style.transition = 'none';
    pill.style.left = (el.offsetLeft) + 'px';
    pill.style.width = el.offsetWidth + 'px';
    pill.style.opacity = '1';
    if(!animate) requestAnimationFrame(function(){ requestAnimationFrame(function(){ pill.style.transition = ''; }); });
  }
  var nav = document.getElementById('primary-nav');
  var navPill = document.getElementById('nav-pill');
  function placeNavPill(animate){
    var active = nav && nav.querySelector('a.active');
    if(active) placePill(nav, navPill, active, animate);
  }
  if(nav){
    placeNavPill(false);
    if(document.fonts && document.fonts.ready) document.fonts.ready.then(function(){ placeNavPill(false); });
    nav.addEventListener('click', function(e){
      var a = e.target.closest('a');
      if(a && !a.classList.contains('active') && !e.metaKey && !e.ctrlKey){ placePill(nav, navPill, a, true); }
    });
  }

  /* ---- header shadow + collapsing title on scroll ---- */
  var masthead = document.getElementById('masthead');
  var title = document.getElementById('site-title');
  var scrolled = null;
  function onScroll(){
    var s = window.scrollY > 40;
    if(s === scrolled) return;
    scrolled = s;
    if(masthead) masthead.classList.toggle('is-elevated', s);
    if(title) title.classList.toggle('collapsed', s);
  }
  window.addEventListener('scroll', onScroll, {passive:true});
  onScroll();

  /* ---- reading progress bar (post pages) ---- */
  var bar = document.getElementById('read-progress-bar');
  var story = document.querySelector('.post-body') || document.querySelector('.post');
  if(bar && story){
    /* measure the text only: start at the first paragraph (skip the graphical
       abstract), with "read" meaning it has passed under the sticky header,
       and finish when the last line reaches the bottom of the screen */
    var startEl = story.querySelector(':scope > :not(figure)') || story;
    var paint = function(){
      var top = masthead ? masthead.getBoundingClientRect().bottom : 0;
      var start = startEl.getBoundingClientRect().top;
      var end = story.getBoundingClientRect().bottom;
      var total = (end - start) - (window.innerHeight - top);
      var done = total > 0 ? (top - start) / total : (end <= window.innerHeight ? 1 : 0);
      done = Math.min(Math.max(done, 0), 1);
      bar.style.transform = 'scaleX(' + done.toFixed(4) + ')';
    };
    paint();
    window.addEventListener('scroll', paint, {passive:true});
    window.addEventListener('resize', paint, {passive:true});
    window.addEventListener('load', paint);
  }

  /* ---- home hero video ---- */
  var hero = document.getElementById('video-hero');
  var inner = document.getElementById('video-hero-inner');
  var video = document.getElementById('hero-video');
  var cta = document.getElementById('post-video-cta');
  if(hero && inner && video){
    var showCta = function(){ if(cta) cta.classList.add('show'); };
    if(reduceMotion){
      showCta();
    } else {
      video.preload = 'auto';
      video.addEventListener('ended', showCta);
      var p = video.play();
      if(p && p.catch) p.catch(showCta);
    }

    var GROW = 480, INSET_Y = 20, RADIUS = window.innerWidth < 600 ? 18 : 28, ticking = false;
    var ease = function(t){ return 1 - Math.pow(1 - t, 3); };
    var update = function(){
      ticking = false;
      var t = reduceMotion ? 0 : ease(Math.min(Math.max(window.scrollY, 0), GROW) / GROW);
      var w = hero.clientWidth, hgt = hero.clientHeight;
      var restW = Math.min(w, (hgt - INSET_Y * 2) * 1.6);
      var insetX = ((w - restW) / 2) * (1 - t);
      var insetY = INSET_Y * (1 - t);
      inner.style.left = insetX + 'px';
      inner.style.right = insetX + 'px';
      inner.style.top = insetY + 'px';
      inner.style.bottom = insetY + 'px';
      inner.style.borderRadius = (RADIUS * (1 - t)) + 'px';
    };
    var req = function(){ if(!ticking){ ticking = true; requestAnimationFrame(update); } };
    update();
    window.addEventListener('scroll', req, {passive:true});
    window.addEventListener('resize', req, {passive:true});
  }

  /* ---- archive: filter papers by topic (?topic=epilepsy is shareable) ---- */
  var chipBox = document.querySelector('.chips');
  if(chipBox){
    var chips = Array.prototype.slice.call(chipBox.querySelectorAll('.chip'));
    var entries = Array.prototype.slice.call(document.querySelectorAll('#entries .entry'));
    var status = document.getElementById('filter-status');
    var applyTopic = function(topic, animate){
      var chip = chipBox.querySelector('.chip[data-topic="' + topic + '"]') || chips[0];
      topic = chip.getAttribute('data-topic');
      chips.forEach(function(c){
        var on = c === chip;
        c.classList.toggle('active', on);
        c.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
      var shown = 0;
      entries.forEach(function(e){
        var match = topic === 'all' || (' ' + e.getAttribute('data-topics') + ' ').indexOf(' ' + topic + ' ') > -1;
        e.classList.toggle('is-hidden', !match);
        e.classList.remove('is-entering');
        if(match){
          shown++;
          if(animate && !reduceMotion){ void e.offsetWidth; e.classList.add('is-entering'); }
        }
      });
      if(status) status.textContent = shown + (shown === 1 ? ' story' : ' stories') + ' shown';
      return topic;
    };
    var params = new URLSearchParams(location.search);
    applyTopic(params.get('topic') || 'all', false);
    chipBox.addEventListener('click', function(e){
      var c = e.target.closest('.chip');
      if(!c) return;
      var topic = applyTopic(c.getAttribute('data-topic'), true);
      var url = topic === 'all' ? location.pathname : location.pathname + '?topic=' + topic;
      try{ history.replaceState(null, '', url); }catch(err){}
    });
  }

  /* ---- About: side tabs (each has its own address, e.g. /about/#work) ---- */
  var sideTabs = Array.prototype.slice.call(document.querySelectorAll('.side-tab'));
  if(sideTabs.length){
    var openTab = function(btn, focus){
      sideTabs.forEach(function(b){
        var on = b === btn;
        b.classList.toggle('active', on);
        b.setAttribute('aria-selected', on ? 'true' : 'false');
        b.tabIndex = on ? 0 : -1;
        document.getElementById(b.getAttribute('aria-controls')).classList.toggle('active', on);
      });
      if(focus) btn.focus();
    };
    var pick = function(btn, focus){
      openTab(btn, focus);
      history.replaceState(null, '', btn === sideTabs[0] ? location.pathname : '#' + btn.id.slice(4));
      /* if the reader is far down a long section, bring the new one into view */
      var main = document.querySelector('.about'), top = main.getBoundingClientRect().top;
      if(top < -40 && getComputedStyle(main).display === 'grid') window.scrollTo({top: 0, behavior: reduceMotion ? 'auto' : 'smooth'});
    };
    var fromHash = function(){
      var btn = document.getElementById('tab-' + location.hash.slice(1));
      if(btn) openTab(btn);
    };
    sideTabs.forEach(function(b, i){
      b.addEventListener('click', function(){ pick(b); });
      b.addEventListener('keydown', function(e){
        var d = {ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1}[e.key];
        if(!d) return;
        e.preventDefault();
        pick(sideTabs[(i + d + sideTabs.length) % sideTabs.length], true);
      });
    });
    window.addEventListener('hashchange', fromHash);
    fromHash();
  }

  /* ---- About: research flow (topic / method / band -> papers) ---- */
  var flow = document.getElementById('flow');
  if(flow){
    var panel = document.getElementById('flow-panel'), flowTitle = document.getElementById('flow-title');
    var each = function(root, sel, fn){ Array.prototype.forEach.call(root.querySelectorAll(sel), fn); };
    var cur = {area: null, method: null};
    var nameOf = function(key, id){ return flow.querySelector('.flow-node[data-' + key + '="' + id + '"]').getAttribute('aria-label'); };
    var fits = function(el, a, m){
      return (!a || el.getAttribute('data-area') === a) && (!m || el.getAttribute('data-method') === m);
    };
    /* The papers open in a sheet from the bottom; the page moves only if the sheet would cover what was chosen. */
    var isOpen = false, backTo = null, opener = null;
    /* Own short scroll, re-aimed every frame: the shrinking header can stop the browser's smooth scroll. */
    var moving = 0, stopMove = function(){ cancelAnimationFrame(moving); };
    ['wheel', 'touchstart', 'keydown', 'pointerdown'].forEach(function(ev){ window.addEventListener(ev, stopMove, {passive: true}); });
    var nudge = function(el){
      stopMove();
      var over = function(){ return el.getBoundingClientRect().bottom + 16 - (window.innerHeight - panel.offsetHeight); };
      if(over() <= 0) return;
      var from = window.scrollY, start = null, MS = reduceMotion ? 0 : 300;
      var step = function(now){
        if(start === null) start = now;
        var t = MS ? Math.min((now - start) / MS, 1) : 1;
        window.scrollTo({top: from + (window.scrollY + over() - from) * (1 - Math.pow(1 - t, 3)), behavior: 'instant'});
        if(now - start < MS + 400) moving = requestAnimationFrame(step);  /* hold while the header settles */
      };
      moving = requestAnimationFrame(step);
    };
    var openPanel = function(from){
      if(!isOpen){ backTo = window.scrollY; opener = from; }
      isOpen = true;
      document.documentElement.classList.add('papers-open');
      panel.querySelector('.flow-list').scrollTop = 0;
      /* sheet: if it would cover what was tapped, move up just enough to keep it in sight */
      if(from && flow.contains(from)){
        nudge(from);
      }
    };
    var closePanel = function(byKey){
      if(!isOpen) return;
      isOpen = false;
      stopMove();
      paint(null, null);
      document.documentElement.classList.remove('papers-open');
      window.scrollTo({top: backTo, behavior: 'instant'});
      if(byKey && opener) opener.focus({preventScroll: true});
    };
    var choose = function(a, m, from){
      if(isOpen && cur.area === a && cur.method === m){ closePanel(); return; }
      paint(a, m);
      openPanel(from);
    };
    var paint = function(a, m){
      cur = {area: a, method: m};
      var any = !!(a || m), seenA = {}, seenM = {};
      flow.classList.toggle('has-focus', any);
      each(flow, '.flow-band', function(b){
        var on = any && fits(b, a, m);
        b.classList.toggle('is-on', on);
        if(on){ seenA[b.getAttribute('data-area')] = 1; seenM[b.getAttribute('data-method')] = 1; }
      });
      each(flow, '.flow-node', function(n){
        var na = n.getAttribute('data-area'), nm = n.getAttribute('data-method');
        n.classList.toggle('is-on', !!(na ? seenA[na] : seenM[nm]));
        n.setAttribute('aria-pressed', any && (na ? na === a : nm === m) ? 'true' : 'false');
      });
      if(!isOpen && !any) return;
      each(panel, 'li', function(li){ li.hidden = !fits(li, a, m); });
      flowTitle.textContent = any ? [a && nameOf('area', a), m && nameOf('method', m)].filter(Boolean).join(' · ') : 'All papers and abstracts';
    };
    each(flow, '.flow-band', function(b){
      b.addEventListener('click', function(){ choose(b.getAttribute('data-area'), b.getAttribute('data-method'), b); });
    });
    each(flow, '.flow-node', function(n){
      var a = n.getAttribute('data-area'), m = n.getAttribute('data-method');
      var near = function(on){ each(flow, '.flow-band', function(b){ b.classList.toggle('is-near', on && fits(b, a, m)); }); };
      n.addEventListener('click', function(){ choose(a, m, n); });
      n.addEventListener('keydown', function(e){ if(e.key === 'Enter' || e.key === ' '){ e.preventDefault(); choose(a, m, n); } });
      n.addEventListener('mouseenter', function(){ near(true); });
      n.addEventListener('mouseleave', function(){ near(false); });
    });
    var showAll = document.getElementById('flow-all');
    showAll.addEventListener('click', function(){
      openPanel(showAll); paint(null, null);
    });
    document.getElementById('flow-close').addEventListener('click', function(e){ closePanel(e.detail === 0); });
    document.addEventListener('keydown', function(e){ if(e.key === 'Escape') closePanel(true); });
    document.addEventListener('click', function(e){
      if(isOpen && !panel.contains(e.target) && !e.target.closest('.flow-node, .flow-band, .flow-all')) closePanel();
    });
  }

  /* ---- copy / share link ---- */
  document.addEventListener('click', function(e){
    var btn = e.target.closest('[data-copy]');
    if(!btn) return;
    var url = btn.getAttribute('data-copy');
    var label = btn.querySelector('span');
    var done = function(){
      btn.classList.add('copied');
      if(label){ var old = label.textContent; label.textContent = 'Copied'; setTimeout(function(){ label.textContent = old; btn.classList.remove('copied'); }, 1800); }
    };
    if(navigator.clipboard && navigator.clipboard.writeText){
      navigator.clipboard.writeText(url).then(done, function(){ window.prompt('Copy this link:', url); });
    } else {
      window.prompt('Copy this link:', url);
    }
  });
})();
