// Validates the question bank and runs the exam logic in a minimal fake DOM.
const fs = require('fs');
const path = require('path');
const dist = process.argv[2];
const assert = require('assert');

global.window = {};
eval(fs.readFileSync(path.join(dist, 'questions.js'), 'utf8'));
const Q = window.VCA_EXAMS[1];
const split = [4, 2, 2, 5, 4, 4, 6, 6, 2, 2, 1, 2];
assert.strictEqual(Q.length, 40, 'needs 40 questions');
split.forEach((n, i) => assert.strictEqual(Q.filter(q => q.t === i + 1).length, n, 'topic ' + (i + 1)));
const dist3 = [0, 0, 0];
Q.forEach((q, i) => {
  assert.ok([0, 1, 2].includes(q.c), 'correct index q' + i);
  dist3[q.c]++;
  ['en', 'pl', 'ro', 'uk', 'tr', 'ru', 'bg', 'es', 'pt', 'hu', 'ar'].forEach(l => {
    assert.strictEqual(q[l].length, 5, `q${i} ${l} needs 5 strings`);
    q[l].forEach(s => assert.ok(typeof s === 'string' && s.trim().length > 1, `q${i} ${l} empty`));
    assert.strictEqual(new Set(q[l].slice(1, 4)).size, 3, `q${i} ${l} duplicate options`);
  });
});
console.log('bank ok; correct-answer positions A/B/C:', dist3.join('/'));

// Minimal DOM
function node(tag) {
  return {
    tag, children: [], attrs: {}, listeners: {}, textContent: '',
    get firstChild() { return this.children[0]; },
    appendChild(c) { this.children.push(c); return c; },
    removeChild(c) { this.children.splice(this.children.indexOf(c), 1); },
    setAttribute(k, v) { this.attrs[k] = v; },
    addEventListener(e, f) { this.listeners[e] = f; },
    scrollIntoView() {},
  };
}
const root = node('div');
function find(n, pred, acc = []) { if (pred(n)) acc.push(n); n.children.forEach(c => find(c, pred, acc)); return acc; }
global.document = {
  createElement: node,
  getElementById: id => id === 'app' ? root : find(root, n => n.attrs.id === id)[0],
};
global.setInterval = () => 1; global.clearInterval = () => {};

for (const lang of ['en', 'pl', 'ro', 'uk', 'tr', 'ru', 'bg', 'es', 'pt', 'hu', 'ar']) {
  const page = fs.readFileSync(path.join(dist, lang, 'index.html'), 'utf8');
  const inline = page.match(/<script>(window\.VCA_LANG=.*?)<\/script>/s)[1];
  root.children = [];
  eval(inline);
  eval(fs.readFileSync(path.join(dist, 'app.js'), 'utf8'));
  assert.strictEqual(window.VCA_UI.topics.length, 12);
  const click = cls => find(root, n => (n.attrs.class || '').split(' ').includes(cls))[0].listeners.click();
  // run 1: answer everything correctly through the UI
  click('big');
  Q.forEach((q, i) => {
    find(root, n => n.attrs.role === 'radio')[q.c].listeners.click();
    const btns = find(root, n => n.attrs.class === 'btn');
    btns[btns.length - 1].listeners.click(); // next, or finish on the last question
  });
  let res = find(root, n => (n.attrs.class || '').startsWith('result'))[0];
  assert.ok(res.attrs.class.includes('pass'), lang + ' all-correct should pass');
  assert.ok(find(root, n => n.attrs.class === 'score')[0].textContent.includes('40'));
  assert.strictEqual(find(root, n => (n.attrs.class || '').startsWith('rev')).length, 40);
  // run 2: 25 correct must fail, 26 must pass
  for (const [n, want] of [[25, 'fail'], [26, 'pass']]) {
    window.VCA_TEST.start(1);
    const st = window.VCA_TEST.state();
    Q.forEach((q, i) => { st.answers[i] = i < n ? q.c : (q.c + 1) % 3; });
    window.VCA_TEST.finish();
    res = find(root, m => (m.attrs.class || '').startsWith('result'))[0];
    assert.ok(res.attrs.class.includes(want), `${lang} ${n} correct should ${want}`);
  }
  console.log(lang, 'exam flow ok');
}
