const fs = require('fs');

const data = JSON.parse(fs.readFileSync('./data/convencion_colectiva.json', 'utf8'));

let md = `# Revisión del Texto Extraído (Base de Datos de la App)\n\n`;
md += `> Este documento contiene **exactamente** el texto que está guardado en la base de datos de la aplicación y que se muestra en los modales. Puedes revisarlo para encontrar tablas rotas, errores de formato, u omisiones frente al PDF original.\n\n---\n\n`;

data.modulos.forEach(modulo => {
  md += `# MÓDULO: ${modulo.titulo}\n\n`;
  
  modulo.clausulas.forEach(clausula => {
    md += `## CLÁUSULA ${clausula.numero}: ${clausula.titulo}\n`;
    if (clausula.pagina) {
      md += `*Página de referencia: ${clausula.pagina}*\n\n`;
    }
    
    // Añadimos el contenido tal cual está en el JSON
    if (clausula.contenido) {
      md += `${clausula.contenido}\n\n`;
    } else if (clausula.descripcion) {
       md += `${clausula.descripcion}\n\n`;
    } else {
      md += `*(Sin contenido extraído)*\n\n`;
    }
    
    md += `---\n\n`;
  });
});

fs.writeFileSync('Revision_Base_Datos_App.md', md, 'utf8');
console.log('Archivo de revisión generado.');
