const fs = require('fs');
const data = JSON.parse(fs.readFileSync('./data/convencion_colectiva.json', 'utf8'));

const allText = data.modulos.flatMap(function(m) {
  return m.clausulas.map(function(c) {
    return c.titulo + '\n' + c.contenido;
  });
}).join('\n\n');

const lines = allText.split('\n');

const startC = lines.findIndex(function(l) {
  return l.includes('PLAN DE JUBILACIONES') && !l.includes('ANEXO "C" PLAN DE JUBILACIONES') && !l.includes('ANEXO “C” PLAN DE JUBILACIONES');
});

if (startC !== -1) {
  console.log('--- FOUND PLAN DE JUBILACIONES ---');
  console.log(lines.slice(Math.max(0, startC - 5), startC + 20).join('\n'));
}

const startD = lines.findIndex(function(l) {
  const t = l.trim();
  return t === 'ANEXO "D"' || t === 'ANEXO “D”';
});

if (startD !== -1) {
  console.log('\n--- FOUND ANEXO D ---');
  console.log(lines.slice(Math.max(0, startD - 5), startD + 20).join('\n'));
}

const startE = lines.findIndex(function(l) {
  const t = l.trim();
  return t === 'ANEXO "E"' || t === 'ANEXO “E”';
});

console.log('\n--- INDICES ---');
console.log('C starts near:', startC);
console.log('D starts near:', startD);
console.log('E starts near:', startE);

