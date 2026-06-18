"""
fix_lista_alfabetica.py
Parsea y formatea la Lista Alfabética de Clases de Cargos del Anexo A
del MD de la Convención Colectiva CANTV 2023-2025.

El MD tiene filas con formato:
  N  Nombre del Cargo   Posición Genérica
donde la separación entre Nombre y Posición Genérica es variable.
"""

import re
import os

BACKUP_MD = r"c:\Users\Lucidio\Proyectos\CC23-25\Convencion_Colectiva_CANTV.md.backup"
MD_PATH = r"c:\Users\Lucidio\Proyectos\CC23-25\Convencion_Colectiva_CANTV.md"

# ─────────────────────────────────────────────
# Posiciones Genéricas conocidas para ayudar al parser
# Se usan para detectar el límite Nombre|Posición en líneas ambiguas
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

# Ordenar de más largo a más corto para hacer match greedy
POSICIONES_GENERICAS.sort(key=len, reverse=True)


def parse_lista_from_backup():
    """
    Lee el MD backup y extrae la sección de Lista Alfabética.
    Retorna lista de tuplas (num, nombre, posicion_generica).
    """
    with open(BACKUP_MD, 'r', encoding='utf-8', errors='replace') as f:
        lines = f.readlines()

    # Encontrar inicio de la sección (línea 4948 en el backup, 0-indexed = 4947)
    start_line = None
    end_line = None
    for i, line in enumerate(lines):
        # La sección real de la Lista Alfabética empieza alrededor de la línea 4948
        if re.search(r'LISTA ALFAB.TICA DE CLASES DE CARGOS', line) and start_line is None:
            if i > 4000:
                start_line = i
        # El fin es ANEXO "B" que aparece como título de sección
        if start_line and re.search(r'^ANEXO\s+["\u201c]?B["\u201d]?', line.strip()) and i > start_line + 200:
            end_line = i
            break

    if start_line is None:
        print("ERROR: No se encontró LISTA ALFABÉTICA en el backup")
        return []

    print(f"  Sección encontrada: líneas {start_line+1} a {end_line or 'EOF'}")

    section_lines = lines[start_line:end_line] if end_line else lines[start_line:]

    rows = []
    # Patrón: número al inicio, luego texto de cargo, luego posición genérica
    # Formato típico: "123 Nombre del Cargo   Posición Genérica"
    # o "123 Nombre del Cargo Posición Genérica" (sin separador claro)

    last_num = 0  # Para detectar cuando los números ya no son consecutivos (fin de la lista)
    for raw_line in section_lines:
        line = raw_line.strip().rstrip('\r\n').rstrip()

        # Saltar líneas vacías, encabezados y marcadores de página
        if not line:
            continue
        if '## PÁGINA' in line or '## P' in line[:10]:
            continue
        if re.match(r'^\d{1,3}\s*$', line):  # Solo número de página
            continue
        if 'LISTA ALFAB' in line.upper() or 'POSICI' in line[:20]:
            continue
        if 'Nº Posiciones' in line or 'N° Posiciones' in line:
            continue
        # Si empieza con ANEXO u otra sección, detener
        if re.match(r'^ANEXO\s+', line, re.IGNORECASE):
            break

        # Detectar fila de datos: empieza con número
        m = re.match(r'^(\d+)\s+(.+)', line)
        if not m:
            continue

        # Verificar que el número sea parte de la secuencia creciente de la lista
        num_int = int(m.group(1))
        # La lista va de 1 a ~742; si el número es menor que el anterior-10, probablemente ya salimos
        if num_int < last_num - 10 and last_num > 50:
            break
        last_num = max(last_num, num_int)

        num = m.group(1)
        rest = m.group(2).strip()

        # Intentar separar Nombre|Posición Genérica
        nombre = rest
        posicion = ""

        # Estrategia 1: Buscar posición genérica conocida como sufijo
        for pg in POSICIONES_GENERICAS:
            if rest.endswith(pg):
                nombre_candidate = rest[:-len(pg)].strip()
                if nombre_candidate:
                    nombre = nombre_candidate
                    posicion = pg
                    break
            # También buscar con variantes de acentos (por encoding issues)
            pg_clean = pg.replace('é', '?').replace('ó', '?').replace('á', '?').replace('ú', '?').replace('í', '?')
            if re.search(re.escape(pg_clean) + r'\s*$', rest, re.IGNORECASE):
                # Hacer la separación
                idx_pg = len(rest) - len(pg)
                if idx_pg > 0:
                    nombre = rest[:idx_pg].strip()
                    posicion = rest[idx_pg:].strip()
                    break

        # Estrategia 2: Si hay múltiples espacios, partir allí
        if not posicion:
            multi_space = re.search(r'\s{3,}', rest)
            if multi_space:
                nombre = rest[:multi_space.start()].strip()
                posicion = rest[multi_space.end():].strip()

        # Estrategia 3: Heurística - las últimas 1-3 palabras son la posición
        if not posicion and nombre:
            words = rest.split()
            if len(words) >= 3:
                # Probar partir en las últimas 1, 2, 3 palabras
                for n_split in [1, 2, 3]:
                    candidate_pg = ' '.join(words[-n_split:])
                    candidate_nombre = ' '.join(words[:-n_split])
                    # Una posición genérica típica es corta (1-4 palabras)
                    if len(candidate_pg) < 35 and candidate_nombre:
                        nombre = candidate_nombre
                        posicion = candidate_pg
                        break

        if nombre:
            rows.append((num, nombre, posicion))

    print(f"  Cargos parseados: {len(rows)}")
    return rows


def build_lista_table(rows):
    """Construye la tabla ASCII con los datos de la Lista Alfabética."""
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


def apply_lista_to_md(rows):
    """Lee el MD actual, reemplaza la sección Lista Alfabética con la tabla formateada."""
    with open(MD_PATH, 'r', encoding='utf-8', errors='replace') as f:
        content = f.read()

    # Buscar la sección en el MD actual
    start_m = re.search(r'LISTA ALFAB[^\n]*\n', content)
    if not start_m:
        print("ERROR: No se encontró LISTA ALFABÉTICA en el MD actual")
        return

    # Buscar el fin (inicio del Anexo B)
    end_m = re.search(r'ANEXO\s+"?B"?', content, re.IGNORECASE)
    if not end_m:
        print("ERROR: No se encontró el final de la sección (Anexo B)")
        return

    start_pos = start_m.start()
    end_pos = end_m.start()

    if end_pos <= start_pos:
        print("ERROR: La posición final es anterior a la inicial")
        return

    print(f"  Reemplazando caracteres {start_pos} a {end_pos} ({end_pos-start_pos:,} chars)")

    table_str = build_lista_table(rows)
    new_section = f"\nLISTA ALFABÉTICA DE CLASES DE CARGOS\n\n{table_str}\n\n"

    new_content = content[:start_pos] + new_section + content[end_pos:]

    with open(MD_PATH, 'w', encoding='utf-8') as f:
        f.write(new_content)

    print(f"  ✓ Lista Alfabética actualizada en el MD")
    print(f"  Tabla: {len(rows)} filas, {len(table_str.splitlines())} líneas")


def main():
    print("=" * 60)
    print("FASE 1B: Lista Alfabética de Clases de Cargos")
    print("=" * 60)

    # Verificar que existe el backup
    if not os.path.exists(BACKUP_MD):
        print(f"ERROR: No existe el backup en {BACKUP_MD}")
        return

    # Parsear desde el backup (fuente limpia)
    print("\nParsando datos del backup...")
    rows = parse_lista_from_backup()

    if not rows:
        print("No se encontraron datos")
        return

    # Mostrar muestra
    print("\nPrimeras 10 filas parseadas:")
    for num, nombre, pos in rows[:10]:
        print(f"  {num:>5}  {nombre:<50}  {pos}")

    print("\nÚltimas 5 filas parseadas:")
    for num, nombre, pos in rows[-5:]:
        print(f"  {num:>5}  {nombre:<50}  {pos}")

    # Aplicar al MD
    print("\nAplicando tabla al MD...")
    apply_lista_to_md(rows)


if __name__ == "__main__":
    main()
