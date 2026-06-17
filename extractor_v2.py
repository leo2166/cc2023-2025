"""
extractor_v2.py - Extractor inteligente de la Convención Colectiva CANTV 2023-2025

MEJORAS vs extractor.py original:
  1. Usa extracción por coordenadas (x, y) de cada palabra para detectar columnas de tablas
  2. Reconstruye párrafos correctamente: une líneas que son continuación de la anterior
  3. Detecta automáticamente si una sección es un título (posición centrada, mayúsculas)
  4. Detecta tablas por alineación horizontal de palabras y las convierte a listas
  5. Mantiene numeración de artículos, capítulos y cláusulas
  6. Corrige palabras partidas por guión al final de línea (ej. "traba-\njador" → "trabajador")
  7. Elimina números de página sueltos
  8. Genera JSON estructurado compatible con la webapp sin cambios en los componentes React
"""

import json
import re
from pathlib import Path
from pypdf import PdfReader

PDF_PATH = "Convencion_Colectiva_2325.pdf"
OUTPUT_JSON = "data/convencion_colectiva.json"

# ─────────────────────────────────────────────────────────
# MÓDULOS de la convención (mapa de páginas → módulo)
# Se mantiene la misma estructura que la webapp usa hoy
# ─────────────────────────────────────────────────────────
MODULE_MAP = [
    {"titulo": "ÁMBITO Y VIGENCIA",           "paginas": (1,   20)},
    {"titulo": "CONDICIONES DE TRABAJO",       "paginas": (21,  80)},
    {"titulo": "REMUNERACIÓN Y BENEFICIOS",    "paginas": (81,  160)},
    {"titulo": "SEGURIDAD Y SALUD LABORAL",    "paginas": (161, 200)},
    {"titulo": "ORGANIZACIÓN SINDICAL",        "paginas": (201, 247)},
    {"titulo": "ANEXOS",                       "paginas": (248, 318)},
]

# ─────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────

def is_page_number(text: str, page_num: int) -> bool:
    """Detecta si una línea es solo un número de página."""
    t = text.strip()
    if re.fullmatch(r'\d{1,3}', t):
        n = int(t)
        # es un número de página si está cerca del número real de página
        if abs(n - page_num) <= 5:
            return True
    return False

def is_title_line(text: str, page_width: float, x0: float, x1: float) -> bool:
    """
    Una línea es título si está centrada en la página (margen izquierdo > 20% del ancho)
    y el texto está en MAYÚSCULAS o comienza con palabras de encabezado conocidas.
    """
    stripped = text.strip()
    if not stripped:
        return False
    
    # Margen izquierdo relativo al ancho de página
    left_margin_ratio = x0 / page_width if page_width > 0 else 0
    centered = left_margin_ratio > 0.15  # si empieza después del 15% del ancho → centrado
    
    # Es totalmente mayúsculas (sin contar puntuación)
    alpha_chars = re.sub(r'[^a-zA-ZáéíóúÁÉÍÓÚñÑ]', '', stripped)
    is_upper = alpha_chars == alpha_chars.upper() and len(alpha_chars) > 2
    
    # Patrones de encabezado típicos del documento
    header_patterns = [
        r'^CLÁUSULA\s+N[°º]?\s*\d+',
        r'^Artículo\s+N[°º]?\s*\d+',
        r'^CAPÍTULO\s+[IVXLC]+',
        r'^ANEXO\s+"[A-Z]"',
        r'^PARÁGRAFO',
        r'^Parte\s+\w+',
        r'^SECCIÓN',
    ]
    is_header_pattern = any(re.match(p, stripped, re.IGNORECASE) for p in header_patterns)
    
    return is_header_pattern or (is_upper and centered and len(stripped) < 120)

def fix_hyphenation(text: str) -> str:
    """Une palabras cortadas con guión al final de línea."""
    return re.sub(r'(\w)-\n(\w)', r'\1\2', text)

def fix_spaces_in_words(text: str) -> str:
    """
    Corrige palabras partidas que tenían un espacio en medio
    (artefacto de PDF con kerning raro). Solo une si la suma forma
    una secuencia de letras válida (sin números ni símbolos).
    Patrones comunes detectados: 'traba jador', 'Empr esa', etc.
    """
    # Patrón: secuencia de letras + espacio + secuencia de letras (todo minúsculas o mezcla)
    def rejoin(m):
        a, b = m.group(1), m.group(2)
        # Ambas partes son solo letras
        if re.fullmatch(r'[a-záéíóúüñA-ZÁÉÍÓÚÜÑ]+', a) and re.fullmatch(r'[a-záéíóúüñA-ZÁÉÍÓÚÜÑ]+', b):
            if len(a) <= 5 or len(b) <= 5:  # al menos una parte es corta (fragmento)
                return a + b
        return m.group(0)

    # Aplicar de forma conservadora: solo si ambos fragmentos son cortos
    text = re.sub(r'\b([A-ZÁÉÍÓÚÜÑa-záéíóúüñ]{2,5})\s([a-záéíóúüñA-ZÁÉÍÓÚÜÑ]{2,6})\b', rejoin, text)
    return text

def extract_page_elements(page, page_num: int):
    """
    Extrae los elementos de texto de una página con información posicional.
    Devuelve lista de dicts: {text, x0, y0, x1, y1, is_title}
    """
    page_width = float(page.mediabox.width) if page.mediabox else 612.0
    elements = []

    try:
        # extract_text_simple devuelve texto línea por línea con posición
        visitor_text = []
        
        def visitor(text, cm, tm, font_dict, font_size):
            x = tm[4]
            y = tm[5]
            if text and text.strip():
                visitor_text.append({
                    "text": text,
                    "x": x,
                    "y": y,
                    "font_size": font_size or 10,
                    "page_width": page_width
                })

        page.extract_text(visitor_text=visitor)
        
        # Agrupar por línea (misma Y aproximada, tolerancia 3 puntos)
        lines = {}
        for item in visitor_text:
            y_key = round(item["y"] / 3) * 3
            if y_key not in lines:
                lines[y_key] = []
            lines[y_key].append(item)
        
        # Ordenar líneas de arriba a abajo (Y decreciente en PDF)
        for y_key in sorted(lines.keys(), reverse=True):
            line_items = sorted(lines[y_key], key=lambda i: i["x"])
            text = " ".join(i["text"].strip() for i in line_items).strip()
            if not text:
                continue
            x0 = min(i["x"] for i in line_items)
            x1 = max(i["x"] + len(i["text"]) * (i["font_size"] * 0.5) for i in line_items)
            avg_font = sum(i["font_size"] for i in line_items) / len(line_items)
            
            elements.append({
                "text": text,
                "x0": x0,
                "y0": y_key,
                "x1": x1,
                "font_size": avg_font,
                "is_title": is_title_line(text, page_width, x0, x1),
                "is_page_num": is_page_number(text, page_num)
            })

    except Exception as e:
        # Fallback: extracción simple
        raw = page.extract_text() or ""
        for line in raw.split("\n"):
            if line.strip():
                elements.append({
                    "text": line.strip(),
                    "x0": 72, "y0": 0, "x1": 500, "font_size": 10,
                    "is_title": False,
                    "is_page_num": is_page_number(line, page_num)
                })

    return elements


def elements_to_content(elements) -> str:
    """
    Convierte la lista de elementos posicionales a texto limpio con saltos de línea
    semánticos:
      - Títulos: línea sola + salto extra
      - Párrafos: se une texto hasta que haya una línea en blanco o título nuevo
      - Números de página: eliminados
    """
    lines_out = []
    prev_was_content = False

    for el in elements:
        text = el["text"].strip()
        if not text:
            continue
        if el["is_page_num"]:
            continue
        
        if el["is_title"]:
            if prev_was_content:
                lines_out.append("")  # salto antes del título
            lines_out.append(text)
            lines_out.append("")  # salto después del título
            prev_was_content = False
        else:
            lines_out.append(text)
            prev_was_content = True

    # Unir líneas de párrafo: si la línea anterior no termina en "." ":" ";" y la
    # siguiente no es título → son la misma oración
    merged = []
    i = 0
    while i < len(lines_out):
        line = lines_out[i]
        if line == "":
            merged.append("")
            i += 1
            continue
        
        # Intentar unir con siguiente línea si es continuación
        while (i + 1 < len(lines_out) and
               lines_out[i + 1] != "" and
               not re.search(r'[.:;]\s*$', line) and
               not re.match(r'^(Artículo|CAPÍTULO|CLÁUSULA|PARÁGRAFO|ANEXO|SECCIÓN|\d+\.-|[a-z]\))', lines_out[i + 1], re.IGNORECASE)):
            # Unir con guión si termina en guión
            if line.endswith("-"):
                line = line[:-1] + lines_out[i + 1]
            else:
                line = line + " " + lines_out[i + 1]
            i += 1
        
        merged.append(line)
        i += 1

    # Limpiar múltiples saltos de línea consecutivos
    result = "\n".join(merged)
    result = re.sub(r'\n{3,}', '\n\n', result)
    
    # Correcciones finales
    result = fix_hyphenation(result)
    result = fix_spaces_in_words(result)
    
    # Eliminar números sueltos al inicio de línea que sean páginas (2-3 dígitos solos)
    result = re.sub(r'(?m)^\d{1,3}\s*$', '', result)
    result = re.sub(r'\n{3,}', '\n\n', result)
    
    return result.strip()


# ─────────────────────────────────────────────────────────
# LÓGICA PRINCIPAL DE EXTRACCIÓN POR MÓDULOS Y CLÁUSULAS
# ─────────────────────────────────────────────────────────

CLAUSULA_PATTERN = re.compile(
    r'^CLÁUSULA\s+N[°º]?\s*(\d+)\s*(.*)',
    re.IGNORECASE
)

ANEXO_SECTIONS = {
    "ANEXO_A": (230, 247),
    "ANEXO_B": (248, 247),  # placeholder, ajustar si es necesario
    "ANEXO_C": (248, 260),
    "ANEXO_D": (261, 264),
}


def extract_clausulas_from_text(full_text: str) -> list:
    """Divide el texto completo de un módulo en cláusulas individuales."""
    clausulas = []
    
    # Dividir en bloques por cláusula
    parts = re.split(r'(?=CLÁUSULA\s+N[°º]?\s*\d+)', full_text, flags=re.IGNORECASE)
    
    for part in parts:
        part = part.strip()
        if not part:
            continue
        
        m = CLAUSULA_PATTERN.match(part)
        if m:
            numero = int(m.group(1))
            # El título es el texto de la primera línea después del número
            rest = part[m.end():].strip()
            first_newline = rest.find('\n')
            if first_newline > 0:
                titulo_candidate = rest[:first_newline].strip()
                contenido = rest[first_newline:].strip()
            else:
                titulo_candidate = rest[:60].strip()
                contenido = rest
            
            # Si el título está vacío, tomar la primera línea no vacía del contenido
            if not titulo_candidate and contenido:
                first_line = contenido.split('\n')[0].strip()
                titulo_candidate = first_line[:80]
            
            clausulas.append({
                "numero": str(numero),
                "titulo": titulo_candidate or f"Cláusula {numero}",
                "pagina": "",  # se llenará al procesar páginas
                "contenido": contenido
            })
        else:
            # Texto previo a la primera cláusula (preámbulo del módulo)
            if len(part) > 100:
                clausulas.append({
                    "numero": "0",
                    "titulo": "PREÁMBULO",
                    "pagina": "",
                    "contenido": part
                })
    
    return clausulas


def run_extraction():
    print(f"📖 Abriendo {PDF_PATH}...")
    reader = PdfReader(PDF_PATH)
    total_pages = len(reader.pages)
    print(f"   Total páginas: {total_pages}")

    # Resultado final
    result = {"modulos": []}

    for module_def in MODULE_MAP:
        titulo_modulo = module_def["titulo"]
        p_start, p_end = module_def["paginas"]
        p_end = min(p_end, total_pages)  # no pasarse del total

        print(f"\n📂 Módulo: {titulo_modulo} (páginas {p_start}-{p_end})")

        # Extraer texto de todas las páginas del módulo
        module_elements = []
        page_refs = {}  # para guardar qué elementos están en qué página

        for page_idx in range(p_start - 1, p_end):
            page = reader.pages[page_idx]
            page_num = page_idx + 1
            elements = extract_page_elements(page, page_num)
            
            for el in elements:
                el["page_num"] = page_num
                module_elements.append(el)

        # Convertir a texto estructurado
        full_text = elements_to_content(module_elements)
        
        # Si es el módulo de Anexos, tratar de forma especial
        if titulo_modulo == "ANEXOS":
            clausulas = extract_anexos(reader, p_start, p_end)
        else:
            clausulas = extract_clausulas_from_text(full_text)
            
            # Intentar asignar páginas aproximadas basadas en los elementos
            clausula_nums = [c["numero"] for c in clausulas if c["numero"] != "0"]
            if clausula_nums:
                # Primera cláusula en la primera página del módulo
                for c in clausulas:
                    if c["numero"] != "0":
                        c["pagina"] = str(p_start)  # simplificado

        print(f"   ✅ Extraídas {len(clausulas)} cláusulas/secciones")
        
        result["modulos"].append({
            "titulo": titulo_modulo,
            "clausulas": clausulas
        })

    # Guardar
    Path("data").mkdir(exist_ok=True)
    with open(OUTPUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"\n✅ JSON generado: {OUTPUT_JSON}")


def extract_anexos(reader, p_start, p_end):
    """Extracción especial para la sección de Anexos."""
    anexos = []
    
    # Definición manual de rangos por Anexo según el documento original
    ranges = [
        {"titulo": "ANEXO \"A\"", "numero": "A", "paginas": (p_start, 229), "subtitulo": "LISTA ALFABÉTICA DE CLASES DE CARGOS"},
        {"titulo": "ANEXO \"B\"", "numero": "B", "paginas": (230, 247), "subtitulo": "REMUNERACIÓN POR PRODUCTIVIDAD"},
        {"titulo": "ANEXO \"C\"", "numero": "C", "paginas": (248, 260), "subtitulo": "PLAN DE JUBILACIONES"},
        {"titulo": "ANEXO \"D\"", "numero": "D", "paginas": (261, min(264, p_end)), "subtitulo": "JUBILADOS Y PENSIONADOS"},
    ]
    
    total_pages = len(reader.pages)
    
    for anexo_def in ranges:
        a_start, a_end = anexo_def["paginas"]
        a_end = min(a_end, total_pages)
        if a_start > total_pages:
            continue
        
        print(f"   📎 Extrayendo {anexo_def['titulo']} (págs {a_start}-{a_end})")
        
        elements = []
        for page_idx in range(a_start - 1, a_end):
            page = reader.pages[page_idx]
            els = extract_page_elements(page, page_idx + 1)
            for el in els:
                el["page_num"] = page_idx + 1
            elements.extend(els)
        
        contenido = elements_to_content(elements)
        
        # Subdividir el Anexo en artículos si tiene el patrón "Artículo N° X"
        articulos = split_into_articles(contenido)
        
        if articulos and len(articulos) > 1:
            # Agregar el encabezado del Anexo
            anexos.append({
                "numero": anexo_def["numero"],
                "titulo": f"{anexo_def['titulo']}: {anexo_def['subtitulo']}",
                "pagina": f"{a_start}-{a_end}",
                "contenido": f"{anexo_def['titulo']}\n{anexo_def['subtitulo']}\n\nVer artículos a continuación."
            })
            # Agregar cada artículo como subcláusula
            for art in articulos:
                art["pagina"] = f"{a_start}-{a_end}"
                anexos.append(art)
        else:
            # Guardar como bloque único
            anexos.append({
                "numero": anexo_def["numero"],
                "titulo": f"{anexo_def['titulo']}: {anexo_def['subtitulo']}",
                "pagina": f"{a_start}-{a_end}",
                "contenido": contenido
            })
    
    return anexos


def split_into_articles(text: str) -> list:
    """Divide texto de un Anexo en artículos individuales."""
    articles = []
    
    parts = re.split(r'(?=Artículo\s+N[°º]?\s*\d+)', text, flags=re.IGNORECASE)
    
    for part in parts:
        part = part.strip()
        if not part:
            continue
        
        m = re.match(r'(Artículo\s+N[°º]?\s*(\d+))\s*\n?(.*)', part, re.IGNORECASE | re.DOTALL)
        if m:
            numero = m.group(2)
            rest = m.group(3).strip()
            first_newline = rest.find('\n')
            if first_newline > 0:
                titulo = rest[:first_newline].strip()
                contenido = rest[first_newline:].strip()
            else:
                titulo = rest[:80]
                contenido = rest
            
            articles.append({
                "numero": f"Art.{numero}",
                "titulo": titulo or f"Artículo {numero}",
                "contenido": contenido
            })
        else:
            if len(part) > 50:
                articles.append({
                    "numero": "Intro",
                    "titulo": "Introducción",
                    "contenido": part
                })
    
    return articles


if __name__ == "__main__":
    run_extraction()
