"""
Aplicação web simples em Flask para consumir a API TranscribePro.

Esta aplicação oferece uma interface online onde o usuário pode fazer upload de um
arquivo de áudio e receber a transcrição e demais resultados fornecidos pela API.

Para executar a aplicação:

1. Instale as dependências: pip install flask requests
2. Execute: python app.py
3. Acesse no navegador o endereço http://localhost:5000
"""

from flask import Flask, render_template, request, redirect, url_for, flash
import requests
import socket

def get_local_ip():
    """Obtém o endereço IP local da máquina."""
    try:
        # Cria um socket para se conectar a um servidor externo
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(0.1)
        # Não é necessário enviar dados, apenas iniciar a conexão
        s.connect(('8.8.8.8', 1))  # Google DNS
        ip = s.getsockname()[0]
    except Exception:
        ip = '127.0.0.1'  # Fallback para localhost
    finally:
        s.close()
    return ip

app = Flask(__name__)
app.secret_key = "chave_secreta_para_sessoes"

# URL base do endpoint de transcrição. Caso a API mude, atualize aqui.
API_URL = "https://transcribepro-backend-ohymxcqbya-uc.a.run.app/api/v1/transcribe"


@app.route("/", methods=["GET", "POST"])
def index():
    """Página inicial: formulário para upload do arquivo de áudio."""
    if request.method == "POST":
        # Obtém o arquivo enviado pelo usuário
        file = request.files.get("file")
        if not file:
            flash("Selecione um arquivo de áudio para enviar.")
            return redirect(request.url)

        # Prepara o dicionário 'files' conforme exigido pelo requests
        # Inclui nome do arquivo, stream e content-type
        files = {"file": (file.filename, file.stream, file.content_type)}

        try:
            # Envia o arquivo para o endpoint de transcrição
            response = requests.post(API_URL, files=files)
            response.raise_for_status()
            result = response.json()
            # Renderiza a página de resultado com os dados retornados
            return render_template("result.html", result=result, filename=file.filename)
        except Exception as err:
            # Exibe mensagem de erro ao usuário
            flash(f"Erro ao processar o áudio: {err}")
            return redirect(request.url)

    return render_template("index.html")


if __name__ == "__main__":
    # Habilita debug=True para auto‑reload durante o desenvolvimento
    # host='0.0.0.0' permite acesso de outros dispositivos na rede
    print("\nAcesse o aplicativo em:")
    print("Local: http://localhost:5001")
    print("Rede: http://" + get_local_ip() + ":5001")
    print("\nPressione CTRL+C para encerrar o servidor\n")
    app.run(host="0.0.0.0", port=5001, debug=True)