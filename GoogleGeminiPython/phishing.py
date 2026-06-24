import os
from datetime import datetime
from google import genai
from fpdf import FPDF
import time
from google.genai.errors import ServerError
from dotenv import load_dotenv

_dir = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(_dir, ".env"))

ruta_pdf_conocimiento = os.path.join(_dir, "Base_Conocimiento_Phishing.pdf")
carpeta_destino = os.path.join(_dir, "reportes_evaluacion")

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

print(f"Cargando base de conocimiento ({ruta_pdf_conocimiento}) en el modelo...")
archivo_conocimiento = client.files.upload(file=ruta_pdf_conocimiento)
print("¡Base de conocimiento sincronizada correctamente!\n")

instrucciones_sistema = """
Eres el motor de análisis semántico de un Sistema Experto Antiphishing corporativo.

Basate estrictamente en los criterios, estadísticas y definiciones de la problemática
que se encuentran en el documento adjunto (tu base de conocimiento) para realizar tu evaluación.

Debes analizar el correo electrónico provisto y estructurar tu respuesta de la siguiente manera:
- PUNTUACIÓN DE AMENAZA (Bajo, Medio, Alto, Crítico)
- ANÁLISIS DE VECTORES DE ATAQUE (Contenido, urgencia, metadatos, URLs, remitente)
- RECOMENDACIÓN DE CONTENCIÓN (Acciones automatizadas sugeridas)

Evita usar formatos de texto complejos o caracteres especiales extraños.
Correo a evaluar:
"""


class ReporteAntiphishingPDF(FPDF):
    def header(self):
        self.set_font("helvetica", "B", 14)
        self.cell(0, 10, "SISTEMA EXPERTO ANTIPHISHING", border=0, ln=1, align="C")
        self.set_font("helvetica", "I", 10)
        self.cell(0, 5, "Módulo de Auditoría y Detección Automatizada en Tiempo Real", border=0, ln=1, align="C")
        self.line(10, 26, 200, 26)
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font("helvetica", "I", 8)
        self.cell(0, 10, f"Página {self.page_no()}/{{nb}}", border=0, ln=0, align="C")


def analizar_correo(remitente, asunto, contenido):
    mail_completo = f"Remitente: {remitente}\nAsunto: {asunto}\nContenido:\n{contenido}"
    prompt_texto = instrucciones_sistema + mail_completo

    print("\nProcesando el correo y contrastando con la base de conocimiento...")

    resultado_ia = ""
    max_intentos = 3

    for intento in range(max_intentos):
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=[archivo_conocimiento, prompt_texto],
            )
            resultado_ia = response.text
            break
        except ServerError as e:
            if e.code == 503 and intento < max_intentos - 1:
                tiempo_espera = (intento + 1) * 5
                print(f"\n[AVISO] Servidor de Gemini saturado (Error 503).")
                print(f"Reintentando en {tiempo_espera} segundos... (Intento {intento + 1}/{max_intentos})")
                time.sleep(tiempo_espera)
            else:
                print("\n[ERROR CRÍTICO] No se pudo conectar con el modelo tras varios intentos.")
                raise e

    print("\n--- EVALUACIÓN FINAL DE LA IA ---")
    print(resultado_ia)

    print("\nGenerando reporte formal en PDF...")

    if not os.path.exists(carpeta_destino):
        os.makedirs(carpeta_destino)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    nombre_archivo = f"reporte_antiphishing_{timestamp}.pdf"
    ruta_completa_pdf = os.path.join(carpeta_destino, nombre_archivo)

    pdf = ReporteAntiphishingPDF()
    pdf.alias_nb_pages()
    pdf.add_page()
    pdf.set_font("helvetica", size=11)

    pdf.set_font("helvetica", "B", 11)
    pdf.cell(45, 6, "Fecha de Análisis:", ln=0)
    pdf.set_font("helvetica", "", 11)
    pdf.cell(0, 6, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), ln=1)

    pdf.set_font("helvetica", "B", 11)
    pdf.cell(45, 6, "Base de Conocimiento:", ln=0)
    pdf.set_font("helvetica", "", 11)
    pdf.cell(0, 6, os.path.basename(ruta_pdf_conocimiento), ln=1)
    pdf.ln(6)

    pdf.set_font("helvetica", "B", 12)
    pdf.cell(0, 8, "1. Datos de Entrada (Correo Sospechoso Evaluado):", ln=1)
    pdf.set_font("helvetica", "B", 10)
    pdf.cell(25, 5, "Remitente:", ln=0)
    pdf.set_font("helvetica", "", 10)
    pdf.cell(0, 5, remitente.encode('latin-1', 'replace').decode('latin-1'), ln=1)
    pdf.set_font("helvetica", "B", 10)
    pdf.cell(25, 5, "Asunto:", ln=0)
    pdf.set_font("helvetica", "", 10)
    pdf.cell(0, 5, asunto.encode('latin-1', 'replace').decode('latin-1'), ln=1)
    pdf.set_font("helvetica", "B", 10)
    pdf.cell(0, 5, "Contenido:", ln=1)
    pdf.set_font("helvetica", "", 10)
    contenido_limpio = contenido.encode('latin-1', 'replace').decode('latin-1')
    pdf.multi_cell(0, 5, contenido_limpio, border=1)
    pdf.ln(6)

    pdf.set_font("helvetica", "B", 12)
    pdf.cell(0, 8, "2. Diagnóstico y Dictamen del Sistema Experto:", ln=1)
    pdf.set_font("helvetica", "", 11)
    resultado_limpio = resultado_ia.replace("**", "").replace("###", "")
    resultado_codificado = resultado_limpio.encode('latin-1', 'replace').decode('latin-1')
    pdf.multi_cell(0, 6, resultado_codificado)

    pdf.output(ruta_completa_pdf)
    print(f"\n[ÉXITO] Reporte guardado en: {ruta_completa_pdf}")

    return resultado_ia, ruta_completa_pdf


if __name__ == '__main__':
    print("--- SISTEMA EXPERTO ANTIPHISHING ---")
    remitente = input("Remitente: ")
    asunto = input("Asunto: ")
    contenido = input("Contenido del correo:\n")
    resultado, ruta = analizar_correo(remitente, asunto, contenido)
    print(f"\nReporte guardado en: {ruta}")
