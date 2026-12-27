(function () {
  'use strict';
  var L = window.VCA_LANG, T = window.VCA_UI, CFG = window.VCA_CONFIG || {};
  var EXAMS = window.VCA_EXAMS || {}, IDS = Object.keys(EXAMS).sort(function (a, b) { return a - b; });
  var QUESTIONS = [], current = null;
  var PASS = 0.65, MINUTES = 60;
  var root = document.getElementById('app');
  var state = null, timerId = null;

  function el(tag, attrs, children) {
    var n = document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) {
      if (k === 'text') n.textContent = attrs[k];
      else if (k === 'onclick') n.addEventListener('click', attrs[k]);
      else n.setAttribute(k, attrs[k]);
    });
    (children || []).forEach(function (c) { if (c) n.appendChild(c); });
    return n;
  }
  function fmt(s, vals) {
    return s.replace(/\{(\w+)\}/g, function (_, k) { return vals[k]; });
  }
  function clear() { while (root.firstChild) root.removeChild(root.firstChild); }

  function start(id) {
    if (EXAMS[id]) { current = id; QUESTIONS = EXAMS[id]; }
    state = { i: 0, answers: QUESTIONS.map(function () { return null; }), end: Date.now() + MINUTES * 60000 };
    clearInterval(timerId);
    timerId = setInterval(tick, 1000);
    renderQuestion();
    root.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  function tick() {
    var left = Math.max(0, state.end - Date.now());
    var t = document.getElementById('timer');
    if (t) {
      var m = Math.floor(left / 60000), s = Math.floor((left % 60000) / 1000);
      t.textContent = m + ':' + (s < 10 ? '0' : '') + s;
    }
    if (left <= 0) finish();
  }

  function renderQuestion() {
    clear();
    var q = QUESTIONS[state.i], d = q[L];
    var answered = state.answers.filter(function (a) { return a !== null; }).length;
    root.appendChild(el('div', { class: 'bar' }, [
      el('span', { text: fmt(T.questionOf, { n: state.i + 1, total: QUESTIONS.length }) }),
      el('span', { text: T.topics[q.t - 1], class: 'topic' }),
      el('span', { id: 'timer', class: 'timer', 'aria-label': T.timeLeft })
    ]));
    root.appendChild(el('h2', { class: 'q', text: d[0] }));
    var list = el('div', { class: 'opts', role: 'radiogroup' });
    [0, 1, 2].forEach(function (k) {
      var chosen = state.answers[state.i] === k;
      list.appendChild(el('button', {
        type: 'button', role: 'radio', 'aria-checked': chosen ? 'true' : 'false',
        class: 'opt' + (chosen ? ' chosen' : ''),
        text: 'ABC'[k] + '. ' + d[k + 1],
        onclick: function () { state.answers[state.i] = k; renderQuestion(); }
      }));
    });
    root.appendChild(list);
    var last = state.i === QUESTIONS.length - 1;
    root.appendChild(el('div', { class: 'nav' }, [
      el('button', { type: 'button', class: 'btn ghost', text: T.prev, onclick: function () { if (state.i > 0) { state.i--; renderQuestion(); } } }),
      el('span', { class: 'count', text: fmt(T.answered, { n: answered, total: QUESTIONS.length }) }),
      last
        ? el('button', { type: 'button', class: 'btn', text: T.finish, onclick: confirmFinish })
        : el('button', { type: 'button', class: 'btn', text: T.next, onclick: function () { state.i++; renderQuestion(); } })
    ]));
    if (!last) root.appendChild(el('p', { class: 'early' }, [
      el('button', { type: 'button', class: 'link', text: T.finishEarly, onclick: confirmFinish })
    ]));
    tick();
  }

  function confirmFinish() {
    var open = state.answers.filter(function (a) { return a === null; }).length;
    if (open > 0 && !state.warned) {
      state.warned = true;
      var p = el('p', { class: 'warn', role: 'alert', text: fmt(T.unanswered, { n: open }) });
      root.appendChild(p);
      return;
    }
    finish();
  }

  function finish() {
    clearInterval(timerId);
    var correct = 0, perTopic = {};
    QUESTIONS.forEach(function (q, i) {
      var ok = state.answers[i] === q.c;
      if (ok) correct++;
      perTopic[q.t] = perTopic[q.t] || [0, 0];
      perTopic[q.t][1]++;
      if (ok) perTopic[q.t][0]++;
    });
    var need = Math.ceil(QUESTIONS.length * PASS);
    var passed = correct >= need;
    clear();
    root.appendChild(el('div', { class: 'result ' + (passed ? 'pass' : 'fail') }, [
      el('h2', { text: passed ? T.passed : T.failed }),
      el('p', { class: 'score', text: fmt(T.score, { n: correct, total: QUESTIONS.length, need: need }) })
    ]));
    var tb = el('table', { class: 'topics' });
    Object.keys(perTopic).forEach(function (t) {
      tb.appendChild(el('tr', {}, [
        el('td', { text: T.topics[t - 1] }),
        el('td', { text: perTopic[t][0] + ' / ' + perTopic[t][1] })
      ]));
    });
    root.appendChild(el('h3', { text: T.byTopic }));
    root.appendChild(tb);
    if (!CFG.paid) root.appendChild(offer(passed));
    root.appendChild(el('h3', { text: T.review }));
    QUESTIONS.forEach(function (q, i) {
      var d = q[L], a = state.answers[i], ok = a === q.c;
      root.appendChild(el('div', { class: 'rev ' + (ok ? 'ok' : 'bad') }, [
        el('p', { class: 'rq', text: (i + 1) + '. ' + d[0] }),
        el('p', { text: T.yourAnswer + ' ' + (a === null ? T.none : d[a + 1]) + (ok ? ' ✓' : ' ✗') }),
        ok ? null : el('p', { text: T.correctAnswer + ' ' + d[q.c + 1] }),
        el('p', { class: 'ex', text: d[4] })
      ]));
    });
    root.appendChild(el('button', { type: 'button', class: 'btn', text: T.again, onclick: function () { start(current); } }));
    if (IDS.length > 1) root.appendChild(el('button', { type: 'button', class: 'btn ghost', text: T.otherExams, onclick: intro }));
    root.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  function offer(passed) {
    // The first line speaks to the result the learner just got.
    var lead = passed ? T.offerPass : T.offerFail;
    var box = el('div', { class: 'offer' }, [
      el('h3', { text: T.offerTitle }),
      lead ? el('p', { class: 'lead', text: lead }) : null,
      el('p', { text: T.offerText })
    ]);
    if (CFG.checkoutUrl) box.appendChild(el('a', { class: 'btn', href: CFG.checkoutUrl, rel: 'noopener', text: T.offerButton }));
    else box.appendChild(el('p', { class: 'soon', text: T.offerSoon }));
    if (CFG.checkoutUrl && T.offerNote) box.appendChild(el('p', { class: 'note', text: T.offerNote }));
    return box;
  }

  function intro() {
    clear();
    clearInterval(timerId);
    if (IDS.length === 1) {
      root.appendChild(el('button', { type: 'button', class: 'btn big', text: T.start, onclick: function () { start(IDS[0]); } }));
    } else {
      var list = el('div', { class: 'examlist' });
      IDS.forEach(function (id, k) {
        list.appendChild(el('button', { type: 'button', class: 'btn big', text: fmt(T.exam, { n: k + 1 }), onclick: function () { start(id); } }));
      });
      root.appendChild(list);
    }
    if (!CFG.paid) root.appendChild(el('p', { class: 'small', text: T.startNote }));
  }

  window.VCA_TEST = { start: start, finish: finish, state: function () { return state; } };
  intro();
})();
