import json

file_path = './data/convencion_colectiva.json'
with open(file_path, 'r', encoding='utf-8') as f:
    data_str = f.read()

broken_table = """EXONERACIÓN
INSTALACIÓN
O MUDANZA
DERECHO DE
SUSCRIPCIÓN
RENTA BÁSICA
DEL PLAN DE
ACCESO LOCAL
ESCOGIDO
No. MAX. IMPULSOS
MENSUALES
100% 100% 100%
100%"""

fixed_list = """TABLA DE EXONERACIÓN:
- Instalación o Mudanza: 100%
- Derecho de Suscripción: 100%
- Renta Básica del Plan de Acceso Local Escogido: 100%
- No. Max. Impulsos Mensuales: 100%"""

# Need to handle exact newlines
if broken_table in data_str:
    data_str = data_str.replace(broken_table, fixed_list)
    print("Fixed with LF")
elif broken_table.replace('\n', '\r\n') in data_str:
    data_str = data_str.replace(broken_table.replace('\n', '\r\n'), fixed_list)
    print("Fixed with CRLF")
else:
    # maybe it has trailing spaces? Let's do a regex replacement
    import re
    # Match EXONERACIÓN down to 100%
    pattern = r"EXONERACIÓN\s*INSTALACIÓN\s*O MUDANZA\s*DERECHO DE\s*SUSCRIPCIÓN\s*RENTA BÁSICA\s*DEL PLAN DE\s*ACCESO LOCAL\s*ESCOGIDO\s*No\. MAX\. IMPULSOS\s*MENSUALES\s*100%\s*100%\s*100%\s*100%"
    data_str, count = re.subn(pattern, fixed_list, data_str)
    if count > 0:
        print(f"Fixed {count} instances via regex")
    else:
        print("Could not find the broken table text")

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(data_str)
