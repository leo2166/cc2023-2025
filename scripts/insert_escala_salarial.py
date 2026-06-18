"""
insert_escala_salarial.py
Inserta la tabla ASCII de Escala Salarial en el MD actual,
entre el encabezado del Anexo A y la Lista Alfabética.
"""

import re

MD_PATH = r"c:\Users\Lucidio\Proyectos\CC23-25\Convencion_Colectiva_CANTV.md"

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
    for num, nivel, cargos, salario in ESCALA_SALARIAL_DATA:
        lines += row_cells([str(num), nivel, cargos, salario])
        lines.append(sep())

    return '\n'.join(lines)


def main():
    print("Insertando tabla Escala Salarial...")

    with open(MD_PATH, 'r', encoding='utf-8', errors='replace') as f:
        content = f.read()

    # En el MD actual, la estructura es:
    # ANEXO "A" ESCALA SALARIAL Y \nLISTA ALFABÉTICA DE CLASES DE CARGOS\n\n[tabla]
    # Queremos insertar la tabla ESCALA SALARIAL antes de LISTA ALFABÉTICA
    
    # Buscar el marcador de la sección del Anexo A con escala salarial
    # (buscar el segundo bloque que tiene tanto ESCALA SALARIAL como LISTA ALFABÉTICA juntos)
    # pero que NO es el índice del documento
    
    # El patrón exacto en el MD actual es:
    # "ANEXO \"A\" ESCALA SALARIAL Y \nLISTA ALFAB"
    # o alguna variante
    
    # Buscar todos los "LISTA ALFAB" y tomar el que sea el encabezado real del Anexo (el primero en el módulo IX)
    lista_hits = list(re.finditer(r'LISTA ALFAB', content))
    print(f"  Ocurrencias de 'LISTA ALFAB': {len(lista_hits)}")
    for hit in lista_hits:
        ctx = content[max(0,hit.start()-80):hit.start()+40]
        print(f"    pos {hit.start()}: ...{ctx.strip()[:80]}...")
    
    # La sección real del Módulo IX empieza con MODULO IX ANEXOS o "ANEXO 'A'"
    # y contiene la tabla. Buscamos el "LISTA ALFAB" que viene después del Módulo IX
    modulo_ix_pos = -1
    for pat in ['MÓDULO IX', 'MODULO IX', 'M\xd3DULO IX']:
        p = content.find(pat)
        if p != -1:
            modulo_ix_pos = p
            break
    
    print(f"\n  Módulo IX encontrado en posición: {modulo_ix_pos}")
    
    # La tabla de Lista Alfabética en el Módulo IX
    # Buscar el LISTA ALFAB que viene DESPUÉS del Módulo IX
    insert_before_pos = None
    for hit in lista_hits:
        if hit.start() > modulo_ix_pos and modulo_ix_pos > 0:
            insert_before_pos = hit.start()
            break
    
    if insert_before_pos is None:
        # Si no encontramos Módulo IX, tomar el primer LISTA ALFAB que va seguido de la tabla
        for hit in lista_hits:
            ctx_after = content[hit.start():hit.start()+200]
            if '+---' in ctx_after or '| N' in ctx_after:
                insert_before_pos = hit.start()
                break
    
    if insert_before_pos is None:
        print("ERROR: No se pudo determinar la posición de inserción")
        return
    
    print(f"  Insertando tabla antes de posición {insert_before_pos}")
    
    # Construir la tabla
    escala_table = build_escala_salarial_table()
    
    # Insertar ANTES del marcador LISTA ALFAB
    insert_text = f"\n\nESCALA SALARIAL\n\n{escala_table}\n\n"
    
    new_content = content[:insert_before_pos] + insert_text + content[insert_before_pos:]
    
    with open(MD_PATH, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print(f"  ✓ Tabla Escala Salarial insertada ({len(escala_table.splitlines())} líneas)")
    print(f"  MD actualizado: {len(new_content):,} caracteres")


if __name__ == "__main__":
    main()
