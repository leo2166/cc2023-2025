"""
extract_tables_pdf.py
Extrae todas las tablas del PDF de la Convención Colectiva CANTV 2023-2025
y las formatea como tablas ASCII art para insertar en el MD y JSON fuente.
"""

import pdfplumber
import json
import sys
import os

PDF_PATH = r"c:\Users\Lucidio\Proyectos\CC23-25\Convencion_Colectiva_2325.pdf"
OUTPUT_DIR = r"c:\Users\Lucidio\Proyectos\CC23-25\scripts\tables_output"

os.makedirs(OUTPUT_DIR, exist_ok=True)


def ascii_table(headers: list, rows: list, col_widths: list = None) -> str:
    """
    Genera una tabla ASCII art con los encabezados y filas dados.
    """
    all_rows = [headers] + rows
    if not col_widths:
        col_widths = [0] * len(headers)
        for row in all_rows:
            for i, cell in enumerate(row):
                if i < len(col_widths):
                    col_widths[i] = max(col_widths[i], len(str(cell)))
    
    def make_separator(char_inner='-', char_cross='+', char_edge='+'):
        parts = [char_edge]
        for w in col_widths:
            parts.append(char_inner * (w + 2))
            parts.append(char_cross)
        return ''.join(parts)
    
    def make_row(cells, pad=' '):
        parts = ['|']
        for i, cell in enumerate(cells):
            w = col_widths[i] if i < len(col_widths) else 10
            parts.append(f' {str(cell):<{w}} |')
        return ''.join(parts)
    
    sep = make_separator('-', '+', '+')
    sep_header = make_separator('=', '+', '+')
    
    lines = []
    lines.append(sep)
    lines.append(make_row(headers))
    lines.append(sep_header)
    for row in rows:
        # Pad row if shorter than headers
        row = list(row) + [''] * (len(headers) - len(row))
        lines.append(make_row(row))
    lines.append(sep)
    return '\n'.join(lines)


def extract_page_tables(pdf_path: str, page_nums: list = None) -> dict:
    """
    Extrae todas las tablas del PDF. Si page_nums se especifica, solo esas páginas.
    Retorna dict: {page_num: [tabla1, tabla2, ...]}
    """
    results = {}
    
    with pdfplumber.open(pdf_path) as pdf:
        total_pages = len(pdf.pages)
        print(f"PDF con {total_pages} páginas")
        
        pages_to_process = page_nums if page_nums else range(total_pages)
        
        for page_idx in pages_to_process:
            if page_idx >= total_pages:
                continue
            page = pdf.pages[page_idx]
            tables = page.extract_tables()
            if tables:
                results[page_idx + 1] = tables  # 1-indexed page numbers
                print(f"  Página {page_idx + 1}: {len(tables)} tabla(s) encontrada(s)")
    
    return results


def extract_all_tables_with_text(pdf_path: str, start_page: int = 1, end_page: int = None) -> None:
    """
    Extrae texto Y tablas de todas las páginas en el rango dado.
    Guarda resultados en archivos de texto.
    """
    with pdfplumber.open(pdf_path) as pdf:
        total_pages = len(pdf.pages)
        end = min(end_page or total_pages, total_pages)
        
        print(f"Procesando páginas {start_page} a {end} de {total_pages}...")
        
        all_results = []
        
        for page_idx in range(start_page - 1, end):
            page = pdf.pages[page_idx]
            page_num = page_idx + 1
            
            tables = page.extract_tables()
            text = page.extract_text()
            
            page_result = {
                "page": page_num,
                "has_tables": len(tables) > 0,
                "tables": tables,
                "text": text or ""
            }
            all_results.append(page_result)
        
        # Guardar resultados
        output_file = os.path.join(OUTPUT_DIR, f"pages_{start_page}_to_{end}.json")
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(all_results, f, ensure_ascii=False, indent=2)
        
        print(f"Guardado en: {output_file}")
        
        # Reporte de páginas con tablas
        pages_with_tables = [r["page"] for r in all_results if r["has_tables"]]
        print(f"\nPáginas con tablas detectadas: {pages_with_tables}")
        
        return all_results


def format_table_as_ascii(table: list) -> str:
    """
    Toma una tabla extraída por pdfplumber (lista de listas) y la formatea como ASCII.
    """
    if not table or not table[0]:
        return ""
    
    # Limpiar celdas None
    cleaned = []
    for row in table:
        cleaned_row = [str(cell).strip() if cell is not None else '' for cell in row]
        cleaned.append(cleaned_row)
    
    # Determinar número de columnas
    num_cols = max(len(row) for row in cleaned)
    
    # Normalizar todas las filas al mismo número de columnas
    for row in cleaned:
        while len(row) < num_cols:
            row.append('')
    
    # Calcular anchos de columna
    col_widths = [0] * num_cols
    for row in cleaned:
        for i, cell in enumerate(row):
            col_widths[i] = max(col_widths[i], len(cell))
    
    # Generar tabla ASCII
    if not cleaned:
        return ""
    
    headers = cleaned[0]
    rows = cleaned[1:] if len(cleaned) > 1 else []
    
    return ascii_table(headers, rows, col_widths)


def scan_for_table_pages(pdf_path: str) -> None:
    """
    Escanea el PDF completo para encontrar páginas con tablas.
    """
    print("Escaneando todo el PDF en busca de tablas...")
    
    with pdfplumber.open(pdf_path) as pdf:
        total = len(pdf.pages)
        print(f"Total de páginas: {total}")
        
        pages_with_tables = []
        
        for i, page in enumerate(pdf.pages):
            tables = page.extract_tables()
            if tables:
                pages_with_tables.append(i + 1)
        
        print(f"\nPáginas con tablas ({len(pages_with_tables)} páginas):")
        print(pages_with_tables)
        
        # Guardar lista
        report_file = os.path.join(OUTPUT_DIR, "pages_with_tables.json")
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump({"pages_with_tables": pages_with_tables, "total_pages": total}, f, indent=2)
        
        print(f"\nReporte guardado en: {report_file}")
        return pages_with_tables


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else "scan"
    
    if command == "scan":
        print("=== FASE 0: Escaneando tablas en el PDF ===")
        scan_for_table_pages(PDF_PATH)
    
    elif command == "extract":
        start = int(sys.argv[2]) if len(sys.argv) > 2 else 1
        end = int(sys.argv[3]) if len(sys.argv) > 3 else None
        print(f"=== Extrayendo páginas {start}–{end or 'fin'} ===")
        extract_all_tables_with_text(PDF_PATH, start, end)
    
    elif command == "format":
        # Formatear tablas ya extraídas
        input_file = sys.argv[2] if len(sys.argv) > 2 else None
        if not input_file:
            print("Uso: python extract_tables_pdf.py format <archivo_json>")
            sys.exit(1)
        
        with open(input_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        for page_data in data:
            if page_data.get("has_tables"):
                print(f"\n{'='*60}")
                print(f"PÁGINA {page_data['page']}")
                print('='*60)
                for i, table in enumerate(page_data["tables"]):
                    print(f"\n--- Tabla {i+1} ---")
                    print(format_table_as_ascii(table))
    
    else:
        print("Comandos disponibles:")
        print("  scan              - Escanear todo el PDF y listar páginas con tablas")
        print("  extract [ini] [fin] - Extraer tablas de páginas específicas")
        print("  format <archivo>  - Formatear tablas extraídas como ASCII")
