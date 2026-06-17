const fs = require('fs');
const data = JSON.parse(fs.readFileSync('./data/convencion_colectiva.json', 'utf8'));
const all = data.modulos.flatMap(function(m) {
  return m.clausulas.map(function(c) {
    return Object.assign({}, c, {modulo: m.titulo, moduloId: m.id});
  });
});

// Buscar donde aparece ANEXO C o ANEXO D en el texto
const resultados = all.filter(function(c) {
  var text = ((c.titulo || '') + ' ' + (c.contenido || '')).toUpperCase();
  return text.includes('ANEXO') && (
    text.includes('ANEXO C') || text.includes('ANEXO D') ||
    text.includes('ANEXO "C"') || text.includes('ANEXO "D"')
  );
});

resultados.forEach(function(c) {
  console.log('Modulo:', c.modulo, '| Num:', c.numero, '| Titulo:', c.titulo, '| Pagina:', c.pagina);
  const snip = (c.contenido || '').substring(0, 400);
  console.log('Contenido:', snip);
  console.log('---');
});

// Ver el modulo ANEXOS completo
console.log('\n=== MODULO ANEXOS ===');
const modAnexos = data.modulos.find(function(m) { return m.titulo === 'ANEXOS'; });
if (modAnexos) {
  modAnexos.clausulas.forEach(function(c) {
    console.log('Num:', c.numero, '| Titulo:', c.titulo, '| Pagina:', c.pagina);
    console.log('Contenido inicio:', (c.contenido || '').substring(0, 200));
    console.log('---');
  });
}
