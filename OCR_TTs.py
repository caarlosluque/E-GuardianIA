import cv2
import pytesseract
from PIL import Image
import wave
import os
from piper import PiperVoice
import subprocess

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'


tiempo_espera = 10
piper = r"C:\Users\Carlos\Downloads\piper_windows_amd64\piper\piper.exe"

def leer_imagen():
    try:
        imagen_original = cv2.imread('test.png')
        imagen_limpia = limpiar_imagen(imagen_original)
        lectura = pytesseract.image_to_string(imagen_limpia, lang='spa', timeout= tiempo_espera)

    except:
        lectura = "Error al leer la imagen"
    
    return lectura


def limpiar_imagen(imagen_original):
    
    imagen_gris = cv2.cvtColor(imagen_original, cv2.COLOR_BGR2GRAY)
    imagen_final = cv2.adaptiveThreshold(
        imagen_gris, 255, 
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
        cv2.THRESH_BINARY, 15, 5
    )

    return imagen_final


print(leer_imagen())

procesada_por_mi = limpiar_imagen(imagen_original = cv2.imread('test.png'))
imagen_ampliada = cv2.resize(procesada_por_mi, None, fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC)
archivo_intermedio = 'imagen_procesada_por_mi.png'
_, binarizada = cv2.threshold(imagen_ampliada, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3,3))
rellenada = cv2.morphologyEx(binarizada, cv2.MORPH_CLOSE, kernel)
lectura = pytesseract.image_to_string(rellenada, lang='spa', timeout= tiempo_espera)


#Arreglar preprocesamiento imagen: problema: relleno de las letras blanco y el fondo blanco, no lo reconoce


#print(lectura)
# 3. ¡IMPORTANTE! Guardamos tu imagen procesada en el disco
cv2.imwrite(archivo_intermedio, rellenada)

# imagen_original = cv2.imread('test.png')
# imagen_gris = cv2.cvtColor(imagen_original, cv2.COLOR_BGR2GRAY)
# imagen_final = cv2.adaptiveThreshold(
#         imagen_gris, 255, 
#         cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
#         cv2.THRESH_BINARY, 15, 5
# )
# lectura = pytesseract.image_to_string(imagen_final, lang='spa', timeout= tiempo_espera)
# print(lectura)
# cv2.imshow("Imagen final", imagen_final)
# cv2.waitKey(0)


#####################################################################


# modelo_voz = "es_ES-carlfm-x_low.onnx"

# print("Cargando el cerebro de la voz... (solo tarda un segundo)")
# voice = PiperVoice.load(modelo_voz)

# # 2. El texto que queremos que lea
# texto_a_leer = leer_imagen()
# archivo_salida = "voz.wav"

# proceso = subprocess.Popen(
#     [piper, "-m", modelo_voz, "-f", archivo_salida],
#     stdin=subprocess.PIPE
# )

# proceso.communicate(input=texto_a_leer.encode("utf-8"))


# print(f"¡Audio guardado como {archivo_salida}!")

# # 4. Reproducir el archivo automáticamente (Este comando de os.system('start...') es para Windows)
# os.system(f"start {archivo_salida}")


