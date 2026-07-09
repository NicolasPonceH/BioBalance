import base64
import sys
import time

try:
    print("[INIT] Verificando importaciones de PyTorch...")
    import torch
    print(f"[OK] PyTorch {torch.__version__} instalado con exito.")
except ImportError:
    print("[ERROR] PyTorch aun no esta instalado o listo.")
    sys.exit(1)

try:
    print("[INIT] Inicializando pipeline local (Descargando pesos de HF si es la primera vez)...")
    from app.services.local_vision import analyze_food_image_local
    print("[OK] Pipeline cargado limpiamente en RAM.")
except Exception as e:
    print(f"[ERROR] Fallo al cargar pipeline: {e}")
    sys.exit(1)

# A dummy 1x1 jpeg image
dummy_jpg = b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x01\x00H\x00H\x00\x00\xff\xdb\x00C\x00\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xc0\x00\x0b\x08\x00\x01\x00\x01\x01\x01\x11\x00\xff\xc4\x00\x1f\x00\x00\x01\x05\x01\x01\x01\x01\x01\x01\x00\x00\x00\x00\x00\x00\x00\x00\x01\x02\x03\x04\x05\x06\x07\x08\t\n\x0b\xff\xda\x00\x08\x01\x01\x00\x00?\x00\x00\xff\xd9'
b64_img = base64.b64encode(dummy_jpg).decode('utf-8')

print("\n--- INFERENCIA DE PRUEBA ---")
start = time.time()
res = analyze_food_image_local(b64_img, None)
print(f"Tomó {time.time()-start:.2f} segundos.")
print("Resultado:")
print(res)
