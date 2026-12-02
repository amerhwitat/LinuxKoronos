import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const html = readFileSync('desktop/web-shell/index.html', 'utf8');
const js = readFileSync('desktop/web-shell/shell.js', 'utf8');
const css = readFileSync('desktop/web-shell/shell.css', 'utf8');

test('all six named desktop profiles are selectable', () => {
  for (const [id, label] of [
    ['chimera', 'ChimeraIIOS'], ['octavian', 'OctavianOS'],
    ['aurora', 'Aurora'], ['koronos', 'Koronos'],
    ['nova', 'Nova'], ['mobile', 'Mobile OS']
  ]) {
    assert.match(html, new RegExp('value="' + id + '"'));
    assert.ok(html.includes(label));
  }
});

test('profile selector and profile persistence are wired', () => {
  assert.match(html, /id="profile"/);
  assert.match(js, /function setProfile\(id\)/);
  assert.match(js, /localStorage\.setItem\(profileKey/);
});

test('shortcut collections use querySelectorAll helper, not single-node querySelector', () => {
  assert.match(js, /\$\$\('\.shortcut'\)/);
  assert.match(js, /\$\$\('\.shortcut',\$\('#icons'\)\)/);
  assert.doesNotMatch(js, /\$\('\.shortcut'\)\.forEach/);
});

test('profile-specific taskbars and mobile layout exist', () => {
  for (const id of ['chimera', 'octavian', 'aurora', 'koronos', 'nova', 'mobile']) {
    assert.ok(css.includes('data-profile="' + id + '"'));
  }
});
