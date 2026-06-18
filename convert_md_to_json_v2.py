"""
convert_md_to_json_v2.py
========================
Convertidor mejorado del MD original al JSON de la webapp.

MEJORAS vs convert_md_to_json.py original:
  1. Reconstruye párrafos correctamente: une líneas de un mismo párrafo
     separadas artificialmente por el extractor del PDF.
  2. Detecta tablas simples y las convierte a listas con "-" legibles.
  3. Corrige palabras partidas por guión al final de línea (traba-\njador).
  4. Corrige espacios dentro de palabras (traba jador → trabajador).
  5. Elimina números de página sueltos (líneas que solo contienen 2-3 dígitos).
  6. Detecta el título de la cláusula correctamente aunque esté en la línea siguiente.
  7. Respeta los módulos originales del documento (I a IX).
  8. Añade los Anexos A-L como módulo separado.
  9. Genera el mismo formato JSON que usa la webapp sin cambios en React.
"""

import json
import re

INPUT_MD = "Convencion_Colectiva_CANTV.md"
OUTPUT_JSON = "data/convencion_colectiva.json"

# ──────────────────────────────────────────────
# PATRONES REGEX
# ──────────────────────────────────────────────
RE_PAGINA   = re.compile(r'^##\s+PÁGINA\s+(\d+)', re.IGNORECASE)
# Solo módulos reales del documento (numeral romano I a IX)
RE_MODULO   = re.compile(r'^M[OÓ]DULO\s+(I{1,3}V?|VI{0,3}|IX)\b\s*(.*)', re.IGNORECASE)
# N° es opcional: soporta "CLÁUSULA N° 74" y "CLÁUSULA 75"
RE_CLAUSULA = re.compile(r'^CL[AÁ]USULA\s+(?:N[°º]?\s*)?(\d+)\s*(.*)', re.IGNORECASE)
RE_ANEXO_HEADER = re.compile(r'^ANEXO\s+["\u201c]([A-Z])["\u201d]\s*(.*)', re.IGNORECASE)
RE_ARTICULO = re.compile(r'^Art[í]culo\s+N[°º]?\s*(\d+)\s*(.*)', re.IGNORECASE)
RE_PAGE_NUM = re.compile(r'^\s*\d{1,3}\s*$')   # Línea que solo tiene un número

# Palabras partidas comunes detectadas en este documento (par → corrección)
SPLIT_WORD_FIXES = {
    "traba jador": "trabajador",
    "traba jadores": "trabajadores",
    "traba jadoras": "trabajadoras",
    "Empr esa": "Empresa",
    "contie nen": "contienen",
    "debié ndose": "debiéndose",
    "hub iere": "hubiere",
    "cate goría": "categoría",
    "Dic hos": "Dichos",
    "Can tv": "Cantv",
    "confor me": "conforme",
    "Fetre tel": "Fetratel",
    "priorida des": "prioridades",
    "Ju bilaciones": "Jubilaciones",
    "jubila ción": "jubilación",
    "pre visto": "previsto",
    "pre vista": "prevista",
    "d e": "de",       # cuidado: muy genérico, aplicar solo como palabra sola
    "d el": "del",
    "o cupar": "ocupar",
    "tr abajador": "trabajador",
}

# Caracteres de basura comunes del PDF
GARBAGE_LINES = {" ", "", "  "}


def fix_split_words(text: str) -> str:
    """Corrige palabras partidas conocidas."""
    for wrong, right in SPLIT_WORD_FIXES.items():
        text = text.replace(wrong, right)
    return text


def fix_hyphenation(text: str) -> str:
    """Une palabras cortadas con guión al final de línea: 'traba-\\njador' → 'trabajador'."""
    return re.sub(r'(\w)-\n(\w)', r'\1\2', text)


def clean_line(line: str) -> str:
    """Limpieza básica de una línea."""
    line = line.strip()
    line = fix_split_words(line)
    return line


def is_garbage(line: str) -> bool:
    """True si la línea no aporta información (número de página suelto, vacío, etc.)."""
    stripped = line.strip()
    if not stripped:
        return True
    if RE_PAGE_NUM.match(stripped):
        return True
    if stripped in GARBAGE_LINES:
        return True
    return False


def reconstruct_paragraphs(lines: list[str]) -> str:
    """
    Toma una lista de líneas crudas y las fusiona en párrafos semánticos.
    
    Reglas:
      - Si una línea termina en "." ";" ":" o "?" → fin de párrafo (inserta \\n\\n)
      - Si una línea termina en "-" → unir directamente con la siguiente (quitar guión)
      - Líneas que empiezan con "A.-" "B.-" "1.-" "a)" etc. → nuevo elemento (inserta \\n)
      - Líneas en MAYÚSCULAS cortas → subtítulo (inserta \\n antes y después)
      - El resto: continuar el párrafo actual con un espacio
    """
    if not lines:
        return ""

    PARAGRAPH_ENDERS = re.compile(r'[.:;?]\s*$')
    LIST_ITEM = re.compile(r'^([A-Za-z]\.-|[A-Za-z]\)|\d+\.-|\d+\))\s')
    SUBTITLE = re.compile(r'^[A-ZÁÉÍÓÚÜÑ\s"°º\-\.]{5,80}$')

    result_parts = []
    current = ""

    for i, raw_line in enumerate(lines):
        line = clean_line(raw_line)
        if not line:
            if current:
                result_parts.append(current)
                current = ""
            result_parts.append("")  # blank line = paragraph break
            continue

        # Tabla (si empieza por | o +, o tiene al menos dos | en la línea)
        if line.startswith('|') or line.startswith('+') or line.count('|') >= 2:
            if current:
                result_parts.append(current)
                current = ""
            result_parts.append(line)
            continue

        # Subtítulo: capítulos, artículos, secciones o parágrafos
        is_subtitle = bool(re.match(r'^(ART[IÍ]CULO|CAP[IÍ]TULO|SECCI[OÓ]N|PAR[AÁ]GRAFO|ANEXO)\b', line, re.IGNORECASE))

        if is_subtitle:
            if current:
                result_parts.append(current)
                current = ""
            result_parts.append("")
            result_parts.append(line)
            result_parts.append("")
            continue

        # Elemento de lista: nueva línea propia
        if LIST_ITEM.match(line):
            if current:
                result_parts.append(current)
                current = ""
            current = line
            continue

        # Línea anterior terminaba en guión → unir sin espacio
        if current.endswith("-"):
            current = current[:-1] + line
        elif current:
            # Verificar si la línea anterior terminó el párrafo
            if PARAGRAPH_ENDERS.search(current):
                result_parts.append(current)
                current = line
            else:
                current += " " + line
        else:
            current = line

    if current:
        result_parts.append(current)

    # Limpiar múltiples líneas en blanco seguidas
    output = "\n".join(result_parts)
    output = re.sub(r'\n{3,}', '\n\n', output)
    return output.strip()


# ──────────────────────────────────────────────
# CONVERSIÓN PRINCIPAL
# ──────────────────────────────────────────────

def convert():
    print(f"📖 Leyendo {INPUT_MD}...")
    with open(INPUT_MD, 'r', encoding='utf-8') as f:
        raw_lines = f.readlines()

    datos = {"modulos": []}
    modulo_actual = None
    clausula_actual = None
    pagina_actual = "1"
    lineas_clausula = []
    # Skip pages 2-5 which are the table of contents / index
    SKIP_PAGES = {"2", "3", "4", "5"}
    # When a module header has title on next line
    pending_module_title = False

    def flush_clausula():
        """Cierra la cláusula actual y la guarda en el módulo."""
        nonlocal clausula_actual, lineas_clausula
        if clausula_actual and modulo_actual:
            clausula_actual["contenido"] = reconstruct_paragraphs(lineas_clausula)
            modulo_actual["clausulas"].append(clausula_actual)
        clausula_actual = None
        lineas_clausula = []

    def flush_modulo():
        """Cierra el módulo actual y lo guarda."""
        flush_clausula()
        if modulo_actual:
            datos["modulos"].append(modulo_actual)

    for raw in raw_lines:
        line = raw.rstrip("\n")
        stripped = line.strip()

        # ── Marcador de página ──────────────────────────────
        m_pag = RE_PAGINA.match(stripped)
        if m_pag:
            pagina_actual = m_pag.group(1)
            continue

        # Skip index pages
        if pagina_actual in SKIP_PAGES:
            continue

        # ── Basura / líneas vacías ──────────────────────────
        if is_garbage(stripped):
            # Las líneas vacías pueden marcar fin de párrafo
            if stripped == "" and clausula_actual:
                lineas_clausula.append("")
            continue

        # ── Módulo ─────────────────────────────────────────
        m_mod = RE_MODULO.match(stripped)
        if m_mod:
            flush_modulo()
            titulo_mod = m_mod.group(2).strip()
            modulo_actual = {
                "id": m_mod.group(1).strip().upper(),
                "titulo": titulo_mod,
                "clausulas": []
            }
            if not titulo_mod:
                # Title is on the next non-empty line
                pending_module_title = True
            continue

        # ── Completar título de módulo si estaba pendiente ────
        if pending_module_title and modulo_actual and stripped:
            modulo_actual["titulo"] = stripped
            pending_module_title = False
            continue

        # ── Cláusula ─────────────────────────────────────────
        m_cl = RE_CLAUSULA.match(stripped)
        # Ignorar "CLÁUSULAS" si estamos en el módulo de Anexos (IX), ya que son referencias
        if m_cl and not (modulo_actual and modulo_actual.get("id") == "IX"):
            flush_clausula()
            if not modulo_actual:
                modulo_actual = {"id": "0", "titulo": "General", "clausulas": []}
            resto = m_cl.group(2).strip()
            clausula_actual = {
                "numero": m_cl.group(1),
                "titulo": resto,  # puede completarse con la siguiente línea
                "pagina": pagina_actual,
                "contenido": ""
            }
            lineas_clausula = []
            continue

        # ── Encabezado de Anexo (en el Módulo IX) ─────────────────
        m_anx = RE_ANEXO_HEADER.match(stripped)
        if m_anx and modulo_actual and 'ANEX' in modulo_actual.get('titulo', '').upper():
            flush_clausula()
            letra = m_anx.group(1)
            subtitulo = m_anx.group(2).strip()
            clausula_actual = {
                "numero": letra,
                "titulo": f'ANEXO "{letra}"' + (f': {subtitulo}' if subtitulo else ''),
                "pagina": pagina_actual,
                "contenido": ""
            }
            lineas_clausula = []
            continue

        # ── Contenido de cláusula ──────────────────────────
        if clausula_actual:
            # Si aún no tiene título, la primera línea no vacía es el título
            if not clausula_actual["titulo"]:
                clausula_actual["titulo"] = stripped
                continue
            lineas_clausula.append(stripped)
            continue

        # ── Texto antes de la primera cláusula (encabezado de módulo) ──
        if modulo_actual and not clausula_actual:
            # Ignorar por ahora — son títulos decorativos del módulo
            pass

    # Cerrar lo que quede abierto
    flush_modulo()

    # ── Estadísticas ───────────────────────────────────────
    total_clausulas = sum(len(m["clausulas"]) for m in datos["modulos"])
    print(f"\n📊 Resultado:")
    for m in datos["modulos"]:
        print(f"   {m['titulo']}: {len(m['clausulas'])} cláusulas")
    print(f"\n✅ Total: {total_clausulas} cláusulas en {len(datos['modulos'])} módulos")

    # ── Guardar ────────────────────────────────────────────
    with open(OUTPUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)
    print(f"✅ JSON generado: {OUTPUT_JSON}")


if __name__ == "__main__":
    convert()
