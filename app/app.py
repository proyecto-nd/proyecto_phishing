import sys
import os
from flask import Flask, request, render_template

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'GoogleGeminiPython'))
from phishing import analizar_correo

app = Flask(__name__)

@app.route("/")
def home():
    return render_template('home.html')


@app.route('/home', methods=['POST'])
def procesar():
    remitente = request.form['remitente']
    asunto = request.form['asunto']
    contenido = request.form['contenido']

    try:
        resultado, ruta_pdf = analizar_correo(remitente, asunto, contenido)
        return render_template('home.html', resultado=resultado, ruta_pdf=ruta_pdf)
    except Exception as e:
        return render_template('home.html', error=str(e))


if __name__ == '__main__':
    app.run(debug=True)
