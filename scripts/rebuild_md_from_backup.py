"""
rebuild_md_from_backup.py
Reconstruye el MD completo desde el backup, aplicando TODAS las correcciones
de tablas en un solo pasada:
  - Fase 1A: Escala Salarial
  - Fase 1B: Lista Alfabética de Cargos (742 cargos)
  - Fase 4: Tabla EPP por Actividad (Anexo L)
  
La Fase 3 (Productividad/Anexo B) se deja para después, ya que esas tablas
requieren un análisis específico de la estructura del Anexo B del backup.
"""

import re
import os
import sys

BACKUP_MD = r"c:\Users\Lucidio\Proyectos\CC23-25\Convencion_Colectiva_CANTV.md.backup"
MD_PATH = r"c:\Users\Lucidio\Proyectos\CC23-25\Convencion_Colectiva_CANTV.md"

# Importar los helpers del script principal
sys.path.insert(0, r"c:\Users\Lucidio\Proyectos\CC23-25\scripts")


# ─────────────────────────────────────────────
# DATOS: ESCALA SALARIAL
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


def wrap_text(text, width):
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


def build_escala_salarial_table():
    WRAP = 55
    headers = ["N°", "Nivel", "Cargos", "Salario Mensual"]
    col_w = [4, 6, WRAP, 15]

    def sep(inner='-', cross='+'):
        return cross + cross.join(inner * (w + 2) for w in col_w) + cross

    def row_cells(cells):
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
# DATOS: LISTA ALFABÉTICA (parsear desde backup)
# ─────────────────────────────────────────────

POSICIONES_GENERICAS = [
    "Abogado I", "Abogado II", "Abogado III",
    "Administrador Soporte",
    "Analista",
    "Asistente Administrativo",
    "Asistente de Almacén", "Asistente de Servicios",
    "Auxiliar de Almacén", "Auxiliar Integral",
    "Ayudante de Chofer",
    "Cablista GGTO",
    "Chofer Integral",
    "Conductor",
    "Consultor", "Consultor I", "Consultor II",
    "Director",
    "Ejecutivo",
    "Especialista",
    "Ingeniero", "Ingeniero I", "Ingeniero II", "Ingeniero III",
    "Instructor",
    "Mensajero Motorizado",
    "Operador",
    "Promotor Comunitario",
    "Representante de Servicios",
    "Secretario Administrativo", "Secretario Administrativo I", "Secretario Administrativo II",
    "Supervisor",
    "Técnico", "Técnico I", "Técnico II", "Técnico III", "Técnico IV",
    "Técnico Avanzado",
    "Técnico en Telecomunicaciones",
    "Técnico Especialista",
    "Técnico Integral",
    "Técnico Automotriz",
    "Entrenante",
    "Auxiliar de Cocina",
]
POSICIONES_GENERICAS.sort(key=len, reverse=True)


def parse_lista_from_backup(lines):
    start_line = None
    end_line = None
    for i, line in enumerate(lines):
        if re.search(r'LISTA ALFAB.TICA DE CLASES DE CARGOS', line) and start_line is None:
            if i > 4000:
                start_line = i
        if start_line and re.search(r'^ANEXO\s+["\u201c]?B["\u201d]?', line.strip()) and i > start_line + 200:
            end_line = i
            break

    print(f"  Lista Alfabética: líneas {start_line+1} a {end_line or 'EOF'} del backup")
    section_lines = lines[start_line:end_line] if end_line else lines[start_line:]

    rows = []
    last_num = 0

    for raw_line in section_lines:
        line = raw_line.strip().rstrip('\r\n').rstrip()
        if not line:
            continue
        if '## PÁGINA' in line or '## P' in line[:10]:
            continue
        if re.match(r'^\d{1,3}\s*$', line):
            continue
        if 'LISTA ALFAB' in line.upper() or 'POSICI' in line[:20]:
            continue
        if 'Nº Posiciones' in line or 'N° Posiciones' in line:
            continue
        if re.match(r'^ANEXO\s+', line, re.IGNORECASE):
            break

        m = re.match(r'^(\d+)\s+(.+)', line)
        if not m:
            continue

        num_int = int(m.group(1))
        if num_int < last_num - 10 and last_num > 50:
            break
        last_num = max(last_num, num_int)

        num = m.group(1)
        rest = m.group(2).strip()

        nombre = rest
        posicion = ""

        for pg in POSICIONES_GENERICAS:
            if rest.endswith(pg):
                nombre_candidate = rest[:-len(pg)].strip()
                if nombre_candidate:
                    nombre = nombre_candidate
                    posicion = pg
                    break

        if not posicion:
            multi_space = re.search(r'\s{3,}', rest)
            if multi_space:
                nombre = rest[:multi_space.start()].strip()
                posicion = rest[multi_space.end():].strip()

        if not posicion and nombre:
            words = rest.split()
            if len(words) >= 3:
                for n_split in [1, 2, 3]:
                    candidate_pg = ' '.join(words[-n_split:])
                    candidate_nombre = ' '.join(words[:-n_split])
                    if len(candidate_pg) < 35 and candidate_nombre:
                        nombre = candidate_nombre
                        posicion = candidate_pg
                        break

        if nombre:
            rows.append((num, nombre, posicion))

    print(f"  Cargos parseados: {len(rows)}")
    return rows


def build_lista_table(rows):
    col_w = [5, 52, 35]

    def sep(inner='-', cross='+'):
        return cross + cross.join(inner * (w + 2) for w in col_w) + cross

    def row_line(cells):
        parts = ['|']
        for i, cell in enumerate(cells):
            w = col_w[i] if i < len(col_w) else 10
            parts.append(f' {str(cell):<{w}} |')
        return ''.join(parts)

    headers = ["Nº", "Posición (Nombre Específico)", "Posición Genérica"]
    table_lines = [sep(), row_line(headers), sep('=')]
    for num, nombre, posicion in rows:
        table_lines.append(row_line([num, nombre, posicion]))
    table_lines.append(sep())

    return '\n'.join(table_lines)


# ─────────────────────────────────────────────
# DATOS: TABLA EPP
# ─────────────────────────────────────────────

def build_epp_table():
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

    act_short = ["Subt.", "Aérea", "Anten.", "Energiz.", "Almac.", "Taller", "Superv.", "C.Datos", "Foránea"]
    epp_col_w = 35
    act_col_w = 8
    col_w = [epp_col_w] + [act_col_w] * len(act_short)

    def sep(inner='-', cross='+'):
        return cross + cross.join(inner * (w + 2) for w in col_w) + cross

    def row_line(cells):
        parts = ['|']
        for i2, cell in enumerate(cells):
            w = col_w[i2] if i2 < len(col_w) else 8
            parts.append(f' {str(cell):<{w}} |')
        return ''.join(parts)

    act_header_1 = ["EPP / Seguridad Industrial"] + act_short
    leyenda = (
        "\nLeyenda de marcas:\n"
        "  X    = Aplica según actividad\n"
        "  X*A  = Solo si la naturaleza de la labor lo requiere\n"
        "  X*B  = Kit para trabajo en postes (arnés clase III, eslinga posicionamiento, etc.)\n"
        "  X*C  = Kit para trabajo en torres (arnés integral, Grillon, descendedor, etc.)\n"
        "  X*D  = Operaciones en sala de motores\n"
        "  X*E  = Con certificación dieléctrica >= 20 Kv\n"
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
# MAIN: Reconstruir MD desde backup
# ─────────────────────────────────────────────

def main():
    print("=" * 60)
    print("RECONSTRUCCIÓN COMPLETA DEL MD DESDE BACKUP (CON PARTICIÓN DE LÍNEAS)")
    print("=" * 60)

    # Leer backup
    print(f"\nLeyendo backup: {BACKUP_MD}")
    with open(BACKUP_MD, 'r', encoding='utf-8', errors='replace') as f:
        backup_lines = f.readlines()
    print(f"  {len(backup_lines):,} líneas leídas")

    # Identificar índices exactos en el backup
    # Escala Salarial empieza en la línea ~4873 (línea 4872 en 0-indexed)
    # Lista Alfabética empieza en la línea ~4948 (línea 4947 en 0-indexed)
    # Anexo B empieza en la línea ~5790 (línea 5789 en 0-indexed)

    # Buscar de forma segura en las líneas
    idx_escala_start = None
    idx_lista_start = None
    idx_anexob_start = None

    for i, line in enumerate(backup_lines):
        # Escala Salarial real está después de la línea 4500
        if i >= 4500 and idx_escala_start is None and "ESCALA SALARIAL" in line:
            idx_escala_start = i
        # Lista Alfabética está después de Escala Salarial
        if idx_escala_start is not None and idx_lista_start is None and "LISTA ALFAB" in line.upper() and i > idx_escala_start:
            idx_lista_start = i
        # Anexo B está después de la Lista Alfabética
        if idx_lista_start is not None and idx_anexob_start is None and "ANEXO" in line.upper() and ('"B"' in line or '“B”' in line) and i > idx_lista_start:
            idx_anexob_start = i

    print(f"  Índices detectados (0-indexed):")
    print(f"    - Escala Salarial real empieza en línea: {idx_escala_start}")
    print(f"    - Lista Alfabética empieza en línea: {idx_lista_start}")
    print(f"    - Anexo B empieza en línea: {idx_anexob_start}")

    if idx_escala_start is None or idx_lista_start is None or idx_anexob_start is None:
        print("  ERROR: No se pudieron encontrar los índices exactos en el backup. Abortando.")
        return

    # Parte 1: Todo antes de la Escala Salarial real (Índice, cláusulas 1 a 106, etc.)
    part1 = "".join(backup_lines[:idx_escala_start])

    # Parte 2: Escala Salarial (Reemplazar por nuestra tabla ASCII)
    escala_table = build_escala_salarial_table()
    part2 = f"\nESCALA SALARIAL\n\n{escala_table}\n\n"

    # Parte 3: Lista Alfabética (Reemplazar por nuestra tabla ASCII parseada)
    rows = parse_lista_from_backup(backup_lines)
    lista_table = build_lista_table(rows)
    part3 = f"\nLISTA ALFABÉTICA DE CLASES DE CARGOS\n\n{lista_table}\n\n"

    # Parte 4: Todo desde Anexo B hasta el final
    part4 = "".join(backup_lines[idx_anexob_start:])

    # Aplicar la Fase EPP sobre part4 para mantenerlo aislado del resto
    print("\n[FASE 4] Tabla EPP por Actividad (Anexo L)...")
    epp_patterns = [
        r'Equipos de protecci[oó]n personal\s*\npor actividad',
        r'EQUIPOS DE PROTECCION PERSONAL POR ACTIVIDAD',
        r'"EQUIPOS DE\s*\nPROTECCION PERSONAL POR ACTIVIDAD"',
        r'Actividades\s*\nTrabajos\s+en\s*\nredes',
    ]
    epp_start = None
    for pat in epp_patterns:
        m = re.search(pat, part4, re.IGNORECASE)
        if m:
            epp_start = m.start()
            print(f"  Encontrado EPP en part4 con patrón: {pat[:50]}")
            break

    if epp_start is not None:
        epp_end_patterns = [
            r'F\)\s+Operaciones en sala de bater[íi]as[.\s]*\n',
            r'sala de bater[íi]as\.\s*\n',
        ]
        epp_end = None
        for pat in epp_end_patterns:
            m = re.search(pat, part4[epp_start:], re.IGNORECASE)
            if m:
                epp_end = epp_start + m.end()
                break

        if epp_end is None:
            m = re.search(r'\n\d+\.\s+En aquellas', part4[epp_start:])
            if m:
                epp_end = epp_start + m.start()

        if epp_end:
            epp_table = build_epp_table()
            new_epp = f"\nEQUIPOS DE PROTECCION PERSONAL POR ACTIVIDAD\n\n{epp_table}\n\n"
            part4 = part4[:epp_start] + new_epp + part4[epp_end:]
            print(f"  ✓ Tabla EPP aplicada")
        else:
            print("  AVISO: No se encontró el fin de la tabla EPP")
    else:
        print("  AVISO: No se encontró la sección EPP en el MD")

    # Unir todo el MD reconstruido
    md = part1 + part2 + part3 + part4

    # Guardar MD reconstruido
    print(f"\nGuardando MD reconstruido: {MD_PATH}")
    with open(MD_PATH, 'w', encoding='utf-8') as f:
        f.write(md)

    md_lines = md.count('\n')
    print(f"  ✓ MD guardado: {len(md):,} caracteres, ~{md_lines:,} líneas")
    print("\n¡Reconstrucción completada con éxito!")


if __name__ == "__main__":
    main()
