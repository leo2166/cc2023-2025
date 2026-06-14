import json
from pypdf import PdfReader

# Ruta de tu documento PDF
archivo_pdf = "Convencion_Colectiva_2325.pdf" 

def extraer_datos():
    reader = PdfReader(archivo_pdf)
    # Estructura inicial según el Dashboard
    datos = {
        "personal_activo": {"clausulas_clave": []},
        "anexo_c": {"beneficios": []},
        "anexo_d": {"beneficios": []}
    }
    
    # Aquí puedes añadir lógica de búsqueda por palabras clave
    # Por ejemplo, buscar páginas que contengan "Cláusula" o "Anexo"
    for page in reader.pages:
        text = page.extract_text()
        # Ejemplo de lógica: si encuentras "Cláusula 32", extraes el texto
        if "Cláusula 32" in text:
            datos["personal_activo"]["clausulas_clave"].append({
                "id": 32, 
                "titulo": "Aumento General", 
                "descripcion": "Extraer texto relevante aquí..."
            })
            
    # Guardar en formato JSON respetando tu formato de decimales (coma)
    # Nota: Python guarda números con punto, pero puedes guardar los montos como strings
    with open('data/data.json', 'w', encoding='utf-8') as f:
        json.dump(datos, f, ensure_ascii=False, indent=4)

if __name__ == "__main__":
    extraer_datos()
    print("Extracción completada. Archivo generado en data/data.json")