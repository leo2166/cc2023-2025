import json
from pypdf import PdfReader

archivo_pdf = "Convencion_Colectiva_2325.pdf"
reader = PdfReader(archivo_pdf)

def extract_pages(start, end):
    texto = ""
    # viewer page 248 is probably index 247
    for i in range(start - 1, end):
        if i < len(reader.pages):
            texto += reader.pages[i].extract_text() + "\n"
    return texto.strip()

# Anexo C is pages 248 to 260 (inclusive) in the viewer
text_anexo_c = extract_pages(248, 260)
# Anexo D is pages 261 to 264 (inclusive) in the viewer
text_anexo_d = extract_pages(261, 264)

# Now we inject this into the JSON
with open('./data/convencion_colectiva.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

for m in data['modulos']:
    if m['titulo'] == 'ANEXOS' or m['titulo'] == 'Anexos':
        # Remove our old incorrectly extracted clauses
        m['clausulas'] = [c for c in m['clausulas'] if 'COMPLETO' not in c.get('titulo', '')]
        
        # Add the true correct ones
        m['clausulas'].insert(0, {
            "titulo": "ANEXO \"D\" COMPLETO",
            "numero": "D",
            "pagina": "261-264",
            "contenido": text_anexo_d
        })
        m['clausulas'].insert(0, {
            "titulo": "ANEXO \"C\" COMPLETO",
            "numero": "C",
            "pagina": "248-260",
            "contenido": text_anexo_c
        })

with open('./data/convencion_colectiva.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"Extracted Anexo C length: {len(text_anexo_c)}")
print(f"Extracted Anexo D length: {len(text_anexo_d)}")
print("Successfully written to convencion_colectiva.json")
