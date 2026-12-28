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

test('single, double and triple clicks have distinct actions', () => {
  assert.match(js, /clickCount>=3/);
  assert.match(js, /linuxkoronos\.desktop\.doubleClickMs/);
  assert.match(js, /function clickInterval\(\)[\s\S]{0,220}150[\s\S]{0,100}1000/);
  assert.match(js, /linuxkoronos\.desktop\.doubleClickDistancePx/);
  assert.match(js, /function clickDistance\(\)[\s\S]{0,180}2[\s\S]{0,100}16/);
  assert.match(js, /lastClickPoint[\s\S]{0,240}clickDistance\(\)/);
  assert.match(js, /clickTimer=setTimeout\([\s\S]{0,260}clickInterval\(\)/);
  assert.match(js, /clickCount===2/);
  assert.match(js, /showProperties\(node\)/);
  assert.match(js, /openApp\(node\.dataset\.app\)/);
});

test('icon presets, Ctrl-wheel resizing and visible scrollbars are wired', () => {
  for (const token of ['large:92', 'medium:56', 'small:32', 'event.ctrlKey', 'addEventListener("wheel"']) {
    assert.ok(js.includes(token), token);
  }
  assert.match(css, /#desktop\s*\{[^}]*overflow:auto/s);
  assert.match(css, /\.window \.body\s*\{[^}]*overflow:auto/s);
  assert.match(css, /scrollbar-width:thin/);
});

test('the hosted browser preview does not claim native kernel or terminal execution', () => {
  assert.ok(html.includes('Browser preview'));
  assert.ok(js.includes('This browser shell does not execute host commands.'));
  assert.ok(js.includes('not a freestanding Koronos desktop kernel'));
});


test('wallpaper presets are selectable and persisted', () => {
  assert.ok(html.includes('id="wallpaper"'));
  assert.match(js, /function setWallpaper\(name\)/);
  assert.match(js, /localStorage\.setItem\(wallpaperKey,name\)/);
  for (const name of ['aurora','marine','glass','night']) {
    assert.ok(css.includes('data-wallpaper="' + name + '"'), name);
  }
});


test('Sunset and NØNOS reference themes are selectable and persisted', () => {
  for (const [id, label] of [['sunset', 'Sunset Forest'], ['nonos', 'NØNOS Systems']]) {
    assert.ok(html.includes('value="' + id + '"'));
    assert.ok(html.includes(label));
    assert.ok(js.includes(id + ':'));
    assert.ok(css.includes('data-profile="' + id + '"'));
  }
  assert.ok(html.includes('id="referenceRail"'));
  assert.match(js, /data-launch-app/);
  assert.ok(css.includes('data-wallpaper="sunset"'));
  assert.ok(css.includes('data-wallpaper="nonos"'));
  assert.ok(html.includes('<option value="sunset">Sunset Lake</option>'));
  assert.ok(html.includes('<option value="nonos">NØNOS Dark</option>'));
});

test('Sunset sample file manager labels demo content instead of claiming host files', () => {
  assert.ok(js.includes('Sample desktop layout'));
  assert.ok(js.includes('Album 1'));
  assert.ok(js.includes('silksong never.png'));
  assert.ok(js.includes('Writeup.txt'));
});
