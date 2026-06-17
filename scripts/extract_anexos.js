const fs = require('fs');
const data = JSON.parse(fs.readFileSync('./data/convencion_colectiva.json', 'utf8'));

// We want to reconstruct the raw text of the whole document
const allText = data.modulos.flatMap(function(m) {
  return m.clausulas.map(function(c) {
    return (c.titulo ? c.titulo + '\n' : '') + (c.contenido || '');
  });
}).join('\n\n');

// Find Anexo C and D boundaries
const lines = allText.split('\n');

// Anexo C starts somewhere. Let's search for "ANEXO “C”" or "PLAN DE JUBILACIONES"
// We saw earlier:
// Line 316 : ANEXO “C” PLAN DE JUBILACIONES
// So let's look for the actual content of Anexo C.
// The index says: ANEXO “C” PLAN DE JUBILACIONES
// But in the body, it might just say "PLAN DE JUBILACIONES" or "ANEXO C".
const idxC_start = lines.findIndex(l => l.includes('PLAN DE JUBILACIONES') && !l.includes('ANEXO “C” PLAN DE JUBILACIONES') && lines.indexOf(l) > 3000);
const idxD_start = lines.findIndex(l => l.trim() === 'ANEXO "D"' || l.trim() === 'ANEXO “D”' && lines.indexOf(l) > 3000);
const idxE_start = lines.findIndex(l => l.trim() === 'ANEXO "E"' || l.trim() === 'ANEXO “E”' && lines.indexOf(l) > 3000);

if (idxC_start !== -1 && idxD_start !== -1 && idxE_start !== -1) {
  // Extract text
  // Wait, let's walk back from idxC_start to see if there is an "ANEXO C" header
  let cHeaderIdx = idxC_start;
  for(let i = idxC_start; i >= idxC_start - 10; i--) {
     if (lines[i].includes('ANEXO') && lines[i].includes('C')) {
         cHeaderIdx = i;
         break;
     }
  }

  const textC = lines.slice(cHeaderIdx, idxD_start).join('\n').trim();
  const textD = lines.slice(idxD_start, idxE_start).join('\n').trim();
  
  console.log("Found Anexo C, length:", textC.length);
  console.log("Found Anexo D, length:", textD.length);

  // Let's add them as specific clean clauses in the ANEXOS module
  const anexosMod = data.modulos.find(m => m.titulo === 'ANEXOS' || m.titulo === 'Anexos');
  
  if (anexosMod) {
    // Remove any old clause that might just be a fragment of these
    // But honestly, it's safer just to prepend them with a special marker
    
    // We will give them very clear titles so we can find them in the frontend
    anexosMod.clausulas.unshift({
      titulo: 'ANEXO "C" COMPLETO: PLAN DE JUBILACIONES',
      numero: 'C',
      pagina: 'N/A',
      contenido: textC
    });

    anexosMod.clausulas.unshift({
      titulo: 'ANEXO "D" COMPLETO: JUBILADOS Y PENSIONADOS',
      numero: 'D',
      pagina: 'N/A',
      contenido: textD
    });

    fs.writeFileSync('./data/convencion_colectiva.json', JSON.stringify(data, null, 2), 'utf8');
    console.log('Successfully added Anexo C and D as separate full clauses.');
  } else {
    console.log('Module ANEXOS not found');
  }

} else {
  console.log('Could not find boundaries:', {idxC_start, idxD_start, idxE_start});
}
