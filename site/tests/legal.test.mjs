import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';

for (const [path, title] of [['privacidade', 'Política de Privacidade'], ['termos', 'Termos de Uso']]) {
  test(`${path}: review notice in place of the unpublished draft`, () => {
    const html = readFileSync(new URL(`../dist/${path}/index.html`, import.meta.url), 'utf8');
    assert.match(html, new RegExp(`<h1>${title}</h1>`));
    assert.match(html, new RegExp(`<title>${title} — em revisão`));
    assert.match(html, /Este documento está em revisão/);
    assert.doesNotMatch(html, /legal-body|PREENCHER ANTES DA PUBLICAÇÃO|<form\b|type="checkbox"/);
    for (const destination of ['/privacidade', '/termos']) assert.ok(html.includes(`href="${destination}"`));
    assert.match(html, /mailto:pedrocarrega5@gmail.com/);
  });
}
