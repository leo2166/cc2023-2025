"""
fix_tables_main.py
Script maestro para corregir TODAS las tablas del MD y JSON de la Convención Colectiva CANTV.
Procesa en orden: Anexo A (Escala Salarial + Lista Alfabética), Anexo B (Productividad), Anexo L (EPP).
"""

import re
import json
import os
import sys

MD_PATH = r"c:\Users\Lucidio\Proyectos\CC23-25\Convencion_Colectiva_CANTV.md"
JSON_PATH = r"c:\Users\Lucidio\Proyectos\CC23-25\data\convencion_colectiva.json"
BACKUP_MD = MD_PATH + ".backup"
BACKUP_JSON = JSON_PATH + ".backup"

# ─────────────────────────────────────────────
# UTILIDADES DE FORMATO ASCII ART
# ─────────────────────────────────────────────

def ascii_table(headers, rows, col_widths=None, wrap_col=None, wrap_width=50):
    """Genera tabla ASCII art con encabezado y filas."""
    all_rows = [headers] + rows
    if not col_widths:
        col_widths = [0] * len(headers)
        for row in all_rows:
            for i, cell in enumerate(row):
                if i < len(col_widths):
                    col_widths[i] = max(col_widths[i], len(str(cell).strip()))

    def sep(inner='-', cross='+'):
        return cross + cross.join(inner * (w + 2) for w in col_widths) + cross

    def row_line(cells):
        parts = ['|']
        for i, cell in enumerate(cells):
            w = col_widths[i] if i < len(col_widths) else 10
            parts.append(f' {str(cell):<{w}} |')
        return ''.join(parts)

    lines = [sep()]
    lines.append(row_line(headers))
    lines.append(sep('='))
    for row in rows:
        row = list(row) + [''] * (len(headers) - len(row))
        lines.append(row_line(row))
    lines.append(sep())
    return '\n'.join(lines)


def wrap_text(text, width):
    """Divide texto en líneas de ancho máximo."""
    words = text.split()
    lines = []
    current = ""
    for w in words:
        if current and len(current) + 1 + len(w) > width:
            lines.append(current)
            current = w
        else:
            current = (current + " " + w).strip()
    if current:
        lines.append(current)
    return lines


# ─────────────────────────────────────────────
# FASE 1A: ESCALA SALARIAL (Anexo A)
# ─────────────────────────────────────────────

ESCALA_SALARIAL_DATA = [
    (1,  "I",     "Entrenante", "476,00"),
    (2,  "II",    "Ayudante de Chofer", "571,20"),
    (3,  "III",   "Mensajero Motorizado - Conductor - Chofer Integral - Auxiliar de Cocina II - Ayudante de Chofer II - Auxiliar de Cocina", "597,72"),
    (4,  "IV",    "Administrador de Soporte", "626,89"),
    (5,  "V",     "Cablista GGTO - Asistente Administrativo GGMC", "658,75"),
    (6,  "VI",    "Asistente de Servicios Internos - Auxiliar Integral en Telecomunicaciones - Operador de Servicios de Información", "704,38"),
    (7,  "VII",   "Asistente de Almacén", "750,01"),
    (8,  "VIII",  "Técnico en Telecomunicaciones I - Técnico Integral de Redes I GGTO", "795,63"),
    (9,  "IX",    "Técnico en Telecomunicaciones II - Ejecutivos Atención al Cliente - Representante de Servicios al Cliente I - Ejecutivo de Telec Públicas Merc Mas - Ejecutivo Gestión de Riesgo y Cobranza - Operador de Centros de Servicios II - Secretario Administrativo I - Promotor Comunitario I - Técnico Integral Automotriz", "841,26"),
    (10, "X",     "Técnico en Telecomunicaciones III - Representante de Servicios al Cliente II - Operador Tráfico Larga Distancia - Secretario Administrativo II", "886,89"),
    (11, "XI",    "Técnico en Telecomunicaciones IV / Conmutación / Red de Acceso / Transmisión - Representante Servicios al Cliente III", "932,52"),
    (12, "XII",   "Técnico Avanzado - Técnico Integral en Telefonía Compartida", "978,15"),
    (13, "XIII",  "Técnico en Sistemas Telecomunicaciones", "1.023,77"),
    (14, "XIV",   "Técnico Especialista de Telecom GGTO - Técnico Especialista Telef. Pública GGTO", "1.066,85"),
    (15, "XV",    "Analistas - Ingeniero de Sistemas de Energía I - Técnico Especialista - Técnico Implementación Red de Acceso - Técnico Operario Línea SMT - Promotor Comunitario II", "1.112,50"),
    (16, "XVI",   "Especialistas - Abogados - Ingenieros - Promotor Comunitario III - Técnico Especialista Línea SMT", "1.160,88"),
    (17, "XVII",  "Consultor - Abogado II", "1.212,19"),
    (18, "XVIII", "Consultor II - Abogado III - Instructores", "1.266,55"),
]

def build_escala_salarial_table():
    """Construye la tabla ASCII de la Escala Salarial con celdas multi-línea."""
    WRAP = 55
    headers = ["N°", "Nivel", "Cargos", "Salario Mensual"]
    col_w = [4, 6, WRAP, 15]

    def sep(inner='-', cross='+'):
        return cross + cross.join(inner * (w + 2) for w in col_w) + cross

    def row_cells(cells):
        """Renderiza celdas posiblemente multi-línea."""
        wrapped = []
        heights = []
        for i, cell in enumerate(cells):
            w = col_w[i] if i < len(col_w) else 20
            lines = wrap_text(str(cell), w)
            if not lines:
                lines = ['']
            wrapped.append(lines)
            heights.append(len(lines))
        max_h = max(heights)
        result = []
        for line_idx in range(max_h):
            parts = ['|']
            for i, wlines in enumerate(wrapped):
                w = col_w[i] if i < len(col_w) else 20
                text = wlines[line_idx] if line_idx < len(wlines) else ''
                parts.append(f' {text:<{w}} |')
            result.append(''.join(parts))
        return result

    lines = [sep()]
    lines += row_cells(headers)
    lines.append(sep('='))
    for i, (num, nivel, cargos, salario) in enumerate(ESCALA_SALARIAL_DATA):
        lines += row_cells([str(num), nivel, cargos, salario])
        lines.append(sep())

    return '\n'.join(lines)


# ─────────────────────────────────────────────
# FASE 1B: LISTA ALFABÉTICA DE CARGOS (Anexo A)
# ─────────────────────────────────────────────

def build_lista_alfabetica_table(md_content):
    """
    Extrae y formatea la Lista Alfabética de Clases de Cargos del MD.
    El MD tiene líneas con formato: 'N  Nombre del Cargo   Posición Genérica'
    """
    # Encontrar la sección
    start_marker = "LISTA ALFABÉTICA DE CLASES DE CARGOS"
    end_marker_candidates = ["ANEXO \"B\"", 'ANEXO "B"']

    start_idx = md_content.find(start_marker)
    if start_idx == -1:
        print("  ERROR: No se encontró 'LISTA ALFABÉTICA DE CLASES DE CARGOS'")
        return None, None, None

    end_idx = len(md_content)
    for em in end_marker_candidates:
        pos = md_content.find(em, start_idx)
        if pos != -1 and pos < end_idx:
            end_idx = pos

    section = md_content[start_idx:end_idx]
    lines = section.split('\n')

    # Parsear líneas de datos: "NNN  Nombre del Cargo  Posición Genérica"
    # Patrón: número seguido de texto de cargo y posición genérica
    cargo_pattern = re.compile(r'^(\d+)\s+(.+?)\s{2,}(.+?)\s*$')

    rows = []
    for line in lines:
        line = line.strip().rstrip('\r')
        if not line or '## PÁGINA' in line or 'Nº Posiciones' in line:
            continue
        # Quitar números de página solos (ej: "157  ")
        if re.match(r'^\d{1,3}\s*$', line):
            continue
        m = cargo_pattern.match(line)
        if m:
            num = m.group(1).strip()
            nombre = m.group(2).strip()
            generica = m.group(3).strip()
            rows.append((num, nombre, generica))

    if not rows:
        print(f"  AVISO: No se parsearon filas de la Lista Alfabética (sección de {len(lines)} líneas)")
        return None, None, None

    print(f"  Encontrados {len(rows)} cargos en la Lista Alfabética")

    # Construir tabla ASCII
    headers = ["Nº", "Posición (Nombre Específico)", "Posición Genérica"]
    col_w = [5, 50, 30]

    def sep(inner='-', cross='+'):
        return cross + cross.join(inner * (w + 2) for w in col_w) + cross

    def row_line(cells):
        parts = ['|']
        for i, cell in enumerate(cells):
            w = col_w[i] if i < len(col_w) else 10
            parts.append(f' {str(cell):<{w}} |')
        return ''.join(parts)

    table_lines = [sep(), row_line(headers), sep('=')]
    for row in rows:
        table_lines.append(row_line(list(row)))
    table_lines.append(sep())

    table_str = '\n'.join(table_lines)

    return table_str, start_idx, end_idx


# ─────────────────────────────────────────────
# FASE 3: TABLAS DE PRODUCTIVIDAD (Anexo B)
# ─────────────────────────────────────────────

def parse_productividad_block(block_lines):
    """
    Parsea un bloque de tabla de productividad del Anexo B.
    Retorna tabla ASCII art.
    
    Estructura típica:
    COLECTIVOS 50%  Indicador1   20%   10%
                    Indicador2   30%   15%
    INDIVIDUAL 40%  Indicador3   80%   30%
    """
    headers = ["CATEGORÍA", "PESO CAT.", "RUBROS / INDICADORES", "PESO RUBRO", "PESO TOTAL"]
    col_w = [12, 9, 45, 11, 11]

    rows = []
    current_cat = ""
    current_peso_cat = ""
    i = 0

    def clean(s):
        return str(s).strip().rstrip('\r')

    while i < len(block_lines):
        line = clean(block_lines[i])
        if not line:
            i += 1
            continue

        # Detectar líneas de categoría principal (COLECTIVOS/INDIVIDUAL/FORMACIÓN)
        cat_match = re.match(r'^(COLECTIVOS|INDIVIDUAL|FORMACI[ÓO]N|Formaci[oó]n)\s+(\d+%)', line, re.IGNORECASE)
        if cat_match:
            current_cat = cat_match.group(1).upper()
            current_peso_cat = cat_match.group(2)
            # El resto de la línea puede tener el primer indicador
            rest = line[cat_match.end():].strip()
            if rest:
                # Intentar extraer indicador y pesos del resto
                pesos = re.findall(r'\d+%', rest)
                rubro = re.sub(r'\s*\d+%.*', '', rest).strip()
                if rubro:
                    p1 = pesos[0] if len(pesos) > 0 else ""
                    p2 = pesos[1] if len(pesos) > 1 else ""
                    rows.append([current_cat, current_peso_cat, rubro, p1, p2])
                    current_cat = ""  # ya se usó para la primera fila
                    current_peso_cat = ""
            i += 1
            continue

        # Línea de indicador/rubro (sin categoría principal)
        # Buscar pesos al final: porcentajes
        pesos = re.findall(r'\d+%', line)
        if len(pesos) >= 2:
            # Extraer texto del rubro (sin los porcentajes del final)
            rubro = re.sub(r'\s+\d+%\s+\d+%\s*$', '', line).strip()
            rubro = re.sub(r'\s+\d+%\s*$', '', rubro).strip()
            p1 = pesos[-2] if len(pesos) >= 2 else ""
            p2 = pesos[-1] if len(pesos) >= 1 else ""
            # Acumular rubro de líneas previas si es continuación
            if rubro:
                rows.append([current_cat, current_peso_cat, rubro, p1, p2])
                current_cat = ""
                current_peso_cat = ""
        elif len(pesos) == 1 and current_cat:
            # Solo un porcentaje - puede ser peso de categoría en línea siguiente
            pass
        i += 1

    if not rows:
        return None

    def sep(inner='-', cross='+'):
        return cross + cross.join(inner * (w + 2) for w in col_w) + cross

    def row_line(cells):
        parts = ['|']
        for i2, cell in enumerate(cells):
            w = col_w[i2] if i2 < len(col_w) else 10
            parts.append(f' {str(cell):<{w}} |')
        return ''.join(parts)

    table_lines = [sep(), row_line(headers), sep('=')]
    for row in rows:
        table_lines.append(row_line(row))
    table_lines.append(sep())

    return '\n'.join(table_lines)


def process_anexo_b(md_content):
    """
    Procesa todo el Anexo B y formatea las tablas de productividad.
    Retorna el contenido del Anexo B con las tablas corregidas.
    """
    # Encontrar Anexo B
    start_markers = ['ANEXO "B"', "ANEXO \"B\""]
    end_markers = ['ANEXO "C"', "ANEXO \"C\""]

    start_idx = -1
    for m in start_markers:
        pos = md_content.find(m)
        if pos != -1:
            start_idx = pos
            break

    if start_idx == -1:
        print("  ERROR: No se encontró Anexo B")
        return md_content

    end_idx = len(md_content)
    for m in end_markers:
        pos = md_content.find(m, start_idx + 100)
        if pos != -1 and pos < end_idx:
            end_idx = pos

    print(f"  Anexo B encontrado: caracteres {start_idx} a {end_idx}")
    anexo_b_section = md_content[start_idx:end_idx]

    # Detectar bloques de tablas de productividad
    # Cada bloque empieza con el nombre del cargo/coordinación y termina antes del siguiente
    # Usar el patrón: línea de título de cargo, luego INDICADORES/PESO/RUBROS/PESO/PESO
    lines = anexo_b_section.split('\n')
    output_lines = []
    i = 0
    tables_found = 0

    while i < len(lines):
        line = lines[i].strip().rstrip('\r')

        # Detectar encabezado de tabla de productividad
        # Patrón: línea con "INDICADORES" y "PESO" y "RUBROS"
        if re.search(r'INDICADORES\s+PESO\s+RUBROS', line, re.IGNORECASE):
            # Buscar hacia atrás el nombre del cargo (1-3 líneas antes)
            title_lines = []
            j = max(0, i - 3)
            while j < i:
                prev = lines[j].strip().rstrip('\r')
                if prev and '## PÁGINA' not in prev and not re.match(r'^\d+\s*$', prev):
                    title_lines.append(prev)
                j += 1

            # Recoger el bloque de la tabla (hasta la siguiente tabla o sección)
            table_block = []
            k = i + 1
            while k < len(lines):
                next_line = lines[k].strip().rstrip('\r')
                # Fin del bloque: nueva tabla, nuevo cargo, fin de sección
                if (re.search(r'INDICADORES\s+PESO\s+RUBROS', next_line, re.IGNORECASE) or
                    re.search(r'^COORDINACI[ÓO]N|^GERENCIA|^SUBGERENCIA', next_line, re.IGNORECASE) or
                    '## PÁGINA' in next_line):
                    break
                table_block.append(lines[k])
                k += 1

            # Formatear el bloque
            table_ascii = parse_productividad_block(table_block)
            if table_ascii:
                if title_lines:
                    output_lines.append(f"\n{'─'*80}")
                    for t in title_lines:
                        output_lines.append(t)
                output_lines.append(table_ascii)
                tables_found += 1
            else:
                # Si no se pudo parsear, dejar el bloque original
                output_lines.append(line)
                for bl in table_block:
                    output_lines.append(bl)

            i = k
            continue

        output_lines.append(lines[i])
        i += 1

    print(f"  Tablas de productividad procesadas: {tables_found}")
    return md_content[:start_idx] + '\n'.join(output_lines) + md_content[end_idx:]


# ─────────────────────────────────────────────
# FASE 4: TABLA EPP POR ACTIVIDAD (Anexo L)
# ─────────────────────────────────────────────

def build_epp_table():
    """Construye la tabla EPP por actividad del Anexo L."""
    
    # Actividades (columnas)
    actividades = [
        "Redes\nSubt.",
        "Redes\nAéreas",
        "Estruct.\nAntenas",
        "Redes\nEnergiz.",
        "Almac.",
        "Talleres",
        "Superv.\nInspecc.",
        "Centros\nDatos",
        "Zonas\nForáneas"
    ]
    
    # EPP / items de seguridad (filas) con sus marcas por actividad
    # X = aplica, XA = aplica si la naturaleza lo requiere, XB = kit postes, XC = kit torres
    # XD = sala motores, XE = cert. dieléctrica, XF = sala baterías
    epp_items = [
        ("Casco de Seg. con barboquejo",       ["X",  "X",  "",   "X",  "X",  "",   "X",  "",   ""   ]),
        ("Anteojos cubre lentes polvo/impacto",["X",  "X",  "",   "X",  "X",  "X",  "X",  "",   ""   ]),
        ("Guantes de Seg. cuero/carnaza",      ["X",  "X",  "",   "X",  "X",  "X",  "",   "",   ""   ]),
        ("Calzado de Seg. tipo brodekin",      ["X",  "X",  "",   "X*E","X",  "X",  "X",  "",   ""   ]),
        ("Respirador contra polvo",            ["X",  "",   "X*A","X",  "X",  "X",  "X",  "",   "X*A"]),
        ("Impermeable (en caso de lluvia)",    ["X",  "X",  "",   "",   "",   "",   "X",  "",   "X"  ]),
        ("Chaleco de Seg. (tráfico)",          ["X",  "X",  "",   "",   "X",  "",   "X",  "",   ""   ]),
        ("Botas plástico caña alta (hule)",    ["",   "X",  "",   "",   "",   "",   "X",  "",   "X*A"]),
        ("Kit protección contra caídas",       ["",   "X*C","X*B","",   "",   "",   "",   "",   ""   ]),
        ("Guantes dieléctricos",               ["",   "X*A","",   "X*A","",   "",   "",   "",   ""   ]),
        ("Protector auditivo (copa)",          ["",   "",   "",   "X*D","X",  "",   "",   "",   ""   ]),
        ("Chaqueta contra el frío",            ["",   "X",  "X",  "X",  "",   "",   "X",  "X",  "X"  ]),
        ("Delantal protector salpicaduras",    ["",   "",   "",   "X*F","",   "",   "",   "",   ""   ]),
        ("Botas de cuero caña alta",           ["",   "",   "",   "",   "",   "",   "X",  "",   "X"  ]),
    ]
    
    # Actividades como columnas cortas
    act_short = ["Subt.", "Aérea", "Anten.", "Energiz.", "Almac.", "Taller", "Superv.", "C.Datos", "Foránea"]
    
    # Anchos de columna
    epp_col_w = 35
    act_col_w = 8
    num_acts = len(act_short)
    col_w = [epp_col_w] + [act_col_w] * num_acts
    
    def sep(inner='-', cross='+'):
        return cross + cross.join(inner * (w + 2) for w in col_w) + cross
    
    def row_line(cells):
        parts = ['|']
        for i2, cell in enumerate(cells):
            w = col_w[i2] if i2 < len(col_w) else 8
            parts.append(f' {str(cell):<{w}} |')
        return ''.join(parts)

    # Línea de encabezado de actividades
    act_header_1 = ["EPP / Seguridad Industrial"] + act_short

    # Nota de leyenda
    leyenda = (
        "\nLeyenda de marcas:\n"
        "  X    = Aplica según actividad\n"
        "  X*A  = Solo si la naturaleza de la labor lo requiere\n"
        "  X*B  = Kit para trabajo en postes (arnés clase III, eslinga posicionamiento, etc.)\n"
        "  X*C  = Kit para trabajo en torres (arnés integral, Grillon, descendedor, etc.)\n"
        "  X*D  = Operaciones en sala de motores\n"
        "  X*E  = Con certificación dieléctrica ≥ 20 Kv\n"
        "  X*F  = Operaciones en sala de baterías\n"
    )

    lines = [sep(), row_line(act_header_1), sep('=')]
    for epp_name, marks in epp_items:
        cells = [epp_name] + marks
        lines.append(row_line(cells))
    lines.append(sep())
    lines.append(leyenda)
    
    return '\n'.join(lines)


# ─────────────────────────────────────────────
# APLICAR CAMBIOS AL MD
# ─────────────────────────────────────────────

def apply_escala_salarial(md_content):
    """Reemplaza la tabla de Escala Salarial en el MD."""
    
    # Marcadores de inicio y fin de la sección de Escala Salarial
    start_marker = "ESCALA SALARIAL \n"
    end_marker = "LISTA ALFABÉTICA DE CLASES DE CARGOS"
    
    # Buscar con variaciones de salto de línea
    start_patterns = [
        "ESCALA SALARIAL\n",
        "ESCALA SALARIAL \n",
        "ESCALA SALARIAL\r\n",
        "ESCALA SALARIAL \r\n",
    ]
    
    start_idx = -1
    for sp in start_patterns:
        pos = md_content.find(sp)
        if pos != -1:
            start_idx = pos
            break
    
    if start_idx == -1:
        # Buscar de forma más flexible
        m = re.search(r'ESCALA SALARIAL\s*\n', md_content)
        if m:
            start_idx = m.start()
    
    if start_idx == -1:
        print("  ERROR: No se encontró 'ESCALA SALARIAL' en el MD")
        return md_content
    
    end_idx = md_content.find(end_marker, start_idx)
    if end_idx == -1:
        print("  ERROR: No se encontró el fin de la Escala Salarial")
        return md_content
    
    # Construir el nuevo contenido
    escala_table = build_escala_salarial_table()
    new_section = f"\nESCALA SALARIAL\n\n{escala_table}\n\n"
    
    result = md_content[:start_idx] + new_section + md_content[end_idx:]
    print(f"  ✓ Escala Salarial reemplazada ({len(escala_table.split(chr(10)))} líneas de tabla)")
    return result


def apply_epp_table(md_content):
    """Reemplaza la tabla EPP por Actividad en el MD."""
    
    # Buscar la sección
    start_marker = "Equipos de protección personal\npor actividad"
    alt_markers = [
        "\"EQUIPOS DE\nPROTECCION PERSONAL POR ACTIVIDAD\"",
        "EQUIPOS DE PROTECCION PERSONAL POR ACTIVIDAD",
        "Equipos de protección personal por actividad",
    ]
    
    start_idx = -1
    for m in alt_markers:
        pos = md_content.find(m)
        if pos != -1:
            start_idx = pos
            break
    
    if start_idx == -1:
        # Buscar el inicio de la tabla EPP por el patrón de actividades
        m = re.search(r'Actividades\s*\nTrabajos\s+\nen\s+\nredes', md_content)
        if m:
            start_idx = m.start()
    
    if start_idx == -1:
        # Buscar por el inicio conocido de la tabla
        m = re.search(r'Actividades\s*[\r\n]+Trabajos', md_content)
        if m:
            start_idx = m.start()
    
    if start_idx == -1:
        print("  ERROR: No se encontró la tabla EPP en el MD")
        return md_content
    
    # Buscar el final de la tabla EPP
    end_marker = "Leyenda:"
    end_idx = md_content.find(end_marker, start_idx)
    
    if end_idx == -1:
        print("  ERROR: No se encontró 'Leyenda:' después de la tabla EPP")
        return md_content
    
    # Encontrar el fin de la leyenda
    # Buscar hasta la próxima sección o fin del bloque
    leyenda_end_pattern = re.search(r'F\)\s+Operaciones en sala de baterías\.?\s*\n', md_content[end_idx:])
    if leyenda_end_pattern:
        end_idx = end_idx + leyenda_end_pattern.end()
    else:
        # Tomar hasta el siguiente artículo
        art_match = re.search(r'\n\s*\d+\.\s+En aquellas', md_content[end_idx:])
        if art_match:
            end_idx = end_idx + art_match.start()
    
    epp_table = build_epp_table()
    new_section = f"\nEQUIPOS DE PROTECCION PERSONAL POR ACTIVIDAD\n\n{epp_table}\n\n"
    
    result = md_content[:start_idx] + new_section + md_content[end_idx:]
    print(f"  ✓ Tabla EPP reemplazada")
    return result


# ─────────────────────────────────────────────
# ACTUALIZAR JSON
# ─────────────────────────────────────────────

def update_json_field(json_data, modulo_titulo, clausula_num, new_content):
    """Actualiza el campo contenido de una cláusula en el JSON."""
    for modulo in json_data.get("modulos", []):
        if modulo_titulo.upper() in modulo.get("titulo", "").upper():
            for clausula in modulo.get("clausulas", []):
                if str(clausula.get("numero", "")) == str(clausula_num):
                    clausula["contenido"] = new_content
                    return True
    return False


def find_and_update_json_anexo(json_data, search_text, new_content_addition):
    """Busca en el JSON un campo que contenga search_text y le agrega la tabla."""
    for modulo in json_data.get("modulos", []):
        for item in modulo.get("clausulas", []) + modulo.get("items", []):
            contenido = item.get("contenido", "")
            if search_text in contenido:
                # Reemplazar el bloque de texto de la tabla con la tabla formateada
                item["contenido"] = new_content_addition
                return True
    return False


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────

def main():
    phase = sys.argv[1] if len(sys.argv) > 1 else "all"
    
    print("="*60)
    print("CORRECCIÓN DE TABLAS - Convención Colectiva CANTV 2023-2025")
    print("="*60)
    
    # Leer MD
    print(f"\nLeyendo MD: {MD_PATH}")
    with open(MD_PATH, 'r', encoding='utf-8') as f:
        md_content = f.read()
    print(f"  {len(md_content):,} caracteres leídos")
    
    # Crear backup si no existe
    if not os.path.exists(BACKUP_MD):
        with open(BACKUP_MD, 'w', encoding='utf-8') as f:
            f.write(md_content)
        print(f"  Backup creado: {BACKUP_MD}")
    
    # Leer JSON
    print(f"\nLeyendo JSON: {JSON_PATH}")
    with open(JSON_PATH, 'r', encoding='utf-8') as f:
        json_data = json.load(f)
    
    if not os.path.exists(BACKUP_JSON):
        with open(BACKUP_JSON, 'w', encoding='utf-8') as f:
            json.dump(json_data, f, ensure_ascii=False, indent=2)
        print(f"  Backup creado: {BACKUP_JSON}")
    
    modified_md = md_content
    
    # ── FASE 1A: Escala Salarial ──
    if phase in ("all", "escala"):
        print("\n[FASE 1A] Procesando Escala Salarial...")
        modified_md = apply_escala_salarial(modified_md)
    
    # ── FASE 1B: Lista Alfabética ──
    if phase in ("all", "lista"):
        print("\n[FASE 1B] Procesando Lista Alfabética de Cargos...")
        table_str, start, end = build_lista_alfabetica_table(modified_md)
        if table_str:
            new_lista_section = f"\nLISTA ALFABÉTICA DE CLASES DE CARGOS\n\n{table_str}\n\n"
            modified_md = modified_md[:start] + new_lista_section + modified_md[end:]
            print(f"  ✓ Lista Alfabética reemplazada")
    
    # ── FASE 3: Productividad ──
    if phase in ("all", "productividad"):
        print("\n[FASE 3] Procesando tablas de Productividad (Anexo B)...")
        modified_md = process_anexo_b(modified_md)
    
    # ── FASE 4: EPP ──
    if phase in ("all", "epp"):
        print("\n[FASE 4] Procesando tabla EPP por Actividad (Anexo L)...")
        modified_md = apply_epp_table(modified_md)
    
    # ── Guardar MD modificado ──
    print(f"\nGuardando MD modificado...")
    with open(MD_PATH, 'w', encoding='utf-8') as f:
        f.write(modified_md)
    print(f"  ✓ MD guardado")
    
    print("\n¡Proceso completado!")
    print(f"  El MD original está respaldado en: {BACKUP_MD}")


if __name__ == "__main__":
    main()
