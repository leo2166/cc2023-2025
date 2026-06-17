import json
import re

def convert_md_to_json(input_file, output_file):
    print(f"Leyendo {input_file}...")
    
    with open(input_file, 'r', encoding='utf-8') as f:
        lineas = f.readlines()

    datos = {
        "modulos": []
    }
    
    modulo_actual = None
    clausula_actual = None
    
    # Expresiones regulares
    re_pagina = re.compile(r'^##\s+PÁGINA\s+(\d+)', re.IGNORECASE)
    re_modulo = re.compile(r'^Módulo\s+([IVX]+)\s+(.*)', re.IGNORECASE)
    re_clausula = re.compile(r'^CLÁUSULA\s+N[°º]?\s*(\d+)', re.IGNORECASE)
    
    pagina_actual = 0
    
    for linea in lineas:
        linea_limpia = linea.strip()
        if not linea_limpia:
            continue
            
        # Ignorar marcadores de página pero guardar el número
        match_pagina = re_pagina.match(linea_limpia)
        if match_pagina:
            pagina_actual = match_pagina.group(1)
            continue
            
        # Detectar Módulos
        match_modulo = re_modulo.match(linea_limpia)
        if match_modulo:
            # Si hay una cláusula abierta, la guardamos asegurando que tenga el contenido
            if clausula_actual and modulo_actual:
                clausula_actual["contenido"] = "\n".join(clausula_actual["contenido_temp"]).strip()
                del clausula_actual["contenido_temp"]
                modulo_actual["clausulas"].append(clausula_actual)
                clausula_actual = None
                
            # Si hay un módulo abierto, lo guardamos
            if modulo_actual:
                datos["modulos"].append(modulo_actual)
                
            modulo_actual = {
                "id": match_modulo.group(1),
                "titulo": match_modulo.group(2).strip(),
                "clausulas": []
            }
            continue
            
        # Detectar Cláusulas
        match_clausula = re_clausula.match(linea_limpia)
        if match_clausula:
            # Guardar la cláusula anterior si existe
            if clausula_actual and modulo_actual:
                clausula_actual["contenido"] = "\n".join(clausula_actual["contenido_temp"]).strip()
                del clausula_actual["contenido_temp"]
                modulo_actual["clausulas"].append(clausula_actual)
            
            # Hay casos donde el título está en la misma línea: "CLÁUSULA N° 1 ÁMBITO DE APLICACIÓN"
            # O en la línea siguiente. Lo manejaremos asumiendo que si hay más texto, es el título.
            resto_linea = linea_limpia[match_clausula.end():].strip()
            
            clausula_actual = {
                "numero": match_clausula.group(1),
                "titulo": resto_linea if resto_linea else "",
                "pagina": pagina_actual,
                "contenido_temp": []
            }
            # Si no hay un módulo activo, creamos uno genérico (no debería pasar si el MD está bien)
            if not modulo_actual:
                modulo_actual = {"id": "0", "titulo": "General", "clausulas": []}
            continue
            
        # Si estamos dentro de una cláusula
        if clausula_actual:
            # Si el título quedó vacío de la línea anterior, esta línea probablemente sea el título
            if not clausula_actual["titulo"] and len(clausula_actual["contenido_temp"]) == 0:
                # Verificamos que no sea solo un número suelto o basura
                if len(linea_limpia) > 3:
                    clausula_actual["titulo"] = linea_limpia
                continue
                
            clausula_actual["contenido_temp"].append(linea_limpia)
            
    # Guardar la última cláusula y módulo
    if clausula_actual and modulo_actual:
        clausula_actual["contenido"] = "\n".join(clausula_actual["contenido_temp"]).strip()
        del clausula_actual["contenido_temp"]
        modulo_actual["clausulas"].append(clausula_actual)
        
    if modulo_actual:
        datos["modulos"].append(modulo_actual)

    # Crear el JSON
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(datos, f, ensure_ascii=False, indent=4)
        
    print(f"¡Éxito! Se han exportado {sum(len(m['clausulas']) for m in datos['modulos'])} cláusulas en {len(datos['modulos'])} módulos a {output_file}.")

if __name__ == "__main__":
    convert_md_to_json("Convencion_Colectiva_CANTV.md", "data/convencion_colectiva.json")
