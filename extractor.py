import json
import re
from pypdf import PdfReader

archivo_pdf = "Convencion_Colectiva_2325.pdf" 

def extraer_datos():
    print(f"Abriendo {archivo_pdf}...")
    try:
        reader = PdfReader(archivo_pdf)
    except Exception as e:
        print(f"Error al abrir el PDF: {e}")
        return

    texto_completo = ""
    for page in reader.pages:
        text = page.extract_text()
        if text:
            texto_completo += text + "\n"

    # Buscar todas las cláusulas explícitamente
    # Formato común: CLÁUSULA N° 32 TÍTULO
    patron = re.compile(r'(CL[AÁ]USULA\s+N[°º]?\s*\d+.*?)(?=(?:CL[AÁ]USULA\s+N[°º]?\s*\d+)|\Z)', re.IGNORECASE | re.DOTALL)
    
    matches = patron.findall(texto_completo)
    
    datos = {
        "clausulas": [],
        "anexo_c": ["Ver PDF para detalles del Anexo C"],
        "anexo_d": ["Ver PDF para detalles del Anexo D"]
    }

    for idx, match in enumerate(matches):
        texto_clausula = match.strip()
        
        # Limpiar saltos de linea dentro del parrafo
        texto_clausula = re.sub(r'(?<!\n)\n(?!\n)', ' ', texto_clausula)
        texto_clausula = re.sub(r' +', ' ', texto_clausula)
        
        # Extraer numero y titulo
        lineas = texto_clausula.split(' ', 4) # CLÁUSULA N° 32 TITULO...
        
        try:
            # Buscar el numero real
            num_match = re.search(r'\d+', texto_clausula[:30])
            num = num_match.group() if num_match else str(idx + 1)
            
            # El titulo es la primera linea mas o menos
            titulo_fin = texto_clausula.find('.', 15)
            if titulo_fin == -1 or titulo_fin > 100:
                titulo_fin = 80
            
            titulo = texto_clausula[15:titulo_fin].strip()
            if not titulo:
                titulo = f"Cláusula {num}"
                
            descripcion = texto_clausula[titulo_fin:].strip()
            
            # Limitar descripcion a 3000 caracteres para no romper el UI
            if len(descripcion) > 3000:
                descripcion = descripcion[:3000] + "... [Texto truncado]"
                
            datos["clausulas"].append({
                "id": num,
                "bloque": "Personal Activo",
                "titulo": titulo,
                "descripcion": descripcion
            })
        except Exception as e:
            continue

    print(f"Se extrajeron {len(datos['clausulas'])} cláusulas.")

    with open('data/data_real.json', 'w', encoding='utf-8') as f:
        json.dump(datos, f, ensure_ascii=False, indent=4)
    print("Archivo data/data_real.json generado.")

if __name__ == "__main__":
    extraer_datos()