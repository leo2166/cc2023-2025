const fs = require('fs');
const file = './data/convencion_colectiva.json';
let data = JSON.parse(fs.readFileSync(file, 'utf8'));

const fixedText = `TABLA DE EXONERACIÓN:
- Instalación o Mudanza: 100%
- Derecho de Suscripción: 100%
- Renta Básica del Plan de Acceso Local Escogido: 100%
- No. Max. Impulsos Mensuales: 100%`;

let fixed = 0;
data.modulos.forEach(m => {
  m.clausulas.forEach(c => {
    if (c.contenido && c.contenido.includes('SERVICIO TELEFÓNICO FIJO RESIDENCIAL')) {
       const original = c.contenido;
       c.contenido = c.contenido.replace(/EXONERACIÓN[\s\S]*?100%\s*100%\s*100%\s*100%/, fixedText);
       // Optional fallback if format is slightly different
       c.contenido = c.contenido.replace(/EXONERACIÓN[\s\S]*?100%\s*\n\s*100%/, fixedText);
       
       if (original !== c.contenido) fixed++;
    }
  });
});

fs.writeFileSync(file, JSON.stringify(data, null, 2), 'utf8');
console.log('Fixed:', fixed);
