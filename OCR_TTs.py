import cv2
import pytesseract
from PIL import Image
import wave
import os
from piper import PiperVoice
import subprocess
import time

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
# pytesseract.pytesseract.tesseract_cmd = r'/usr/bin/tesseract'

tiempo_espera = 10
piper = r"C:\Users\Carlos\Downloads\piper_windows_amd64\piper\piper.exe"

tiempo_total_inicio = time.perf_counter()

def leer_imagen(imagen):
    try:
        imagen_original = cv2.imread(imagen)
        
        # --- CRONÓMETRO 1: Procesado de Imagen (OpenCV) ---
        t_inicio_cv2 = time.perf_counter()
        imagen_limpia = limpiar_imagen(imagen_original)
        t_fin_cv2 = time.perf_counter()
        print(f"Tiempo Procesado OpenCV: {t_fin_cv2 - t_inicio_cv2:.4f} segundos")

        # --- CRONÓMETRO 2: Lectura OCR (Tesseract) ---
        t_inicio_ocr = time.perf_counter()
        lectura = pytesseract.image_to_string(imagen_limpia, lang='spa', timeout= tiempo_espera)
        t_fin_ocr = time.perf_counter()
        print(f"Tiempo Lectura Tesseract: {t_fin_ocr - t_inicio_ocr:.4f} segundos")

    except:
        lectura = "Error al leer la imagen"
    
    return lectura

###############################################################

def limpiar_imagen(imagen_original):
    
    gris = cv2.cvtColor(imagen_original, cv2.COLOR_BGR2GRAY)

    ampliada = cv2.resize(gris, None, fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC)
    promedio_luz = cv2.mean(ampliada)[0]# puede ir de 0 a 255 y la mitad aprox es 127

    
    if promedio_luz < 127:

        imagen_corregida = cv2.bitwise_not(ampliada) #Si el fondo es oscuro realizamos la inversion de colores para que fudnione el adaptative threshold.
    else:
        
        imagen_corregida = ampliada
   

    imagen_final_para_ocr = cv2.adaptiveThreshold(
        imagen_corregida, 
        255, 
        cv2.ADAPTIVE_THRESH_MEAN_C, 
        cv2.THRESH_BINARY_INV, 
        21,  #ignorar el reflejo
        22
    )
    archivo_intermedio = 'imagen_procesada_por_mi.png'
    cv2.imwrite(archivo_intermedio, imagen_final_para_ocr)
    return imagen_final_para_ocr

###################################################################

def limpia_frase(frase):
    t_inicio_filtro = time.perf_counter()
    
    palabras_limpias = []
    for palabra in frase.split():
        palabra_sin_signos = palabra.strip(".,;:()[]{}\"'|%&")

        if len(palabra_sin_signos) > 0 and palabra_sin_signos.isalpha():
            palabras_limpias.append(palabra_sin_signos)

    resultado = " ".join(palabras_limpias)
    
    t_fin_filtro = time.perf_counter()
    print(f"Tiempo Filtrado de Texto: {t_fin_filtro - t_inicio_filtro:.4f} segundos")
    
    return resultado

#####################################################################

def leer_altavoz(imagen):
    modelo_voz = "es_ES-carlfm-x_low.onnx"
    voice = PiperVoice.load(modelo_voz)
    
    # Separado en dos variables para respetar el orden de los cronómetros
    texto_leido = leer_imagen(imagen)
    texto_a_leer = limpia_frase(texto_leido)
    
    print("\nTEXTO A LEER:", texto_a_leer)
    archivo_salida = "voz2.wav"
    
    # --- CRONÓMETRO 4: Generación de Audio (Piper) ---
    t_inicio_audio = time.perf_counter()
    
    proceso = subprocess.Popen(
        [piper, "-m", modelo_voz, "-f", archivo_salida],
        stdin=subprocess.PIPE
    )
    proceso.communicate(input=texto_a_leer.encode("utf-8"))
    
    t_fin_audio = time.perf_counter()
    print(f"Tiempo Generación Audio (Piper): {t_fin_audio - t_inicio_audio:.4f} segundos")
    
    print(f"\n¡Audio guardado como {archivo_salida}!")
    os.system(f"start {archivo_salida}")

# Ejecutamos el programa principal
print("=" * 50)
print("INICIANDO PROCESAMIENTO...")
print("=" * 50)
leer_altavoz('test.png')

# --- CRONÓMETRO FINAL ---
tiempo_total_fin = time.perf_counter()
tiempo_total = tiempo_total_fin - tiempo_total_inicio
print("-" * 50)
print(f"TIEMPO TOTAL DE EJECUCIÓN: {tiempo_total:.4f} segundos")
print("=" * 50)