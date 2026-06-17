const fs = require('fs');
const data = JSON.parse(fs.readFileSync('./data/convencion_colectiva.json', 'utf8'));

// ── DICCIONARIO DE PALABRAS PARTIDAS CONFIRMADAS ─────────────────────────────
const splitWordFixes = [
  ['traba jador', 'trabajador'],
  ['traba jadores', 'trabajadores'],
  ['traba jadoras', 'trabajadoras'],
  ['traba jadora', 'trabajadora'],
  ['contie nen', 'contienen'],
  ['contie ne', 'contiene'],
  ['Empr esa', 'Empresa'],
  ['empr esa', 'empresa'],
  ['debié ndose', 'debiéndose'],
  ['cate goría', 'categoría'],
  ['cate gorías', 'categorías'],
  ['hub iere', 'hubiere'],
  ['hub ieren', 'hubieren'],
  ['Dic hos', 'Dichos'],
  ['dic hos', 'dichos'],
];

let removedPageNums = 0;
let fixedSplitWords = 0;

function cleanContent(text) {
  if (!text) return text;

  // 1. Eliminar números de página solos en sus propias líneas (1-350)
  const lines = text.split('\n');
  const filteredLines = lines.filter(line => {
    const trimmed = line.trim();
    if (/^\d{1,3}$/.test(trimmed)) {
      const num = parseInt(trimmed);
      if (num >= 1 && num <= 350) {
        removedPageNums++;
        return false;
      }
    }
    return true;
  });
  let cleaned = filteredLines.join('\n');

  // 2. Corregir palabras partidas conocidas
  splitWordFixes.forEach(function(pair) {
    const bad = pair[0];
    const good = pair[1];
    // Escape para RegExp
    const escaped = bad.replace(/[-\/\\^$*+?.()|[\]{}]/g, '\\$&');
    const regex = new RegExp(escaped, 'g');
    const before = cleaned;
    cleaned = cleaned.replace(regex, good);
    // Variante capitalizada
    const badCap = bad.charAt(0).toUpperCase() + bad.slice(1);
    const goodCap = good.charAt(0).toUpperCase() + good.slice(1);
    const escapedCap = badCap.replace(/[-\/\\^$*+?.()|[\]{}]/g, '\\$&');
    const regexCap = new RegExp(escapedCap, 'g');
    cleaned = cleaned.replace(regexCap, goodCap);
    if (cleaned !== before) fixedSplitWords++;
  });

  // 3. Limpiar líneas vacías múltiples
  cleaned = cleaned.replace(/\n{3,}/g, '\n\n');

  // 4. Limpiar espacios al inicio/final
  cleaned = cleaned.trim();

  return cleaned;
}

data.modulos.forEach(function(modulo) {
  modulo.clausulas.forEach(function(clausula) {
    clausula.contenido = cleanContent(clausula.contenido);
    if (clausula.titulo) {
      clausula.titulo = clausula.titulo.trim();
    }
  });
});

fs.writeFileSync('./data/convencion_colectiva.json', JSON.stringify(data, null, 2), 'utf8');
console.log('Números de página eliminados: ' + removedPageNums);
console.log('Palabras partidas corregidas: ' + fixedSplitWords);
