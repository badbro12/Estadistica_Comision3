from flask import Flask, render_template, request
import csv, io


app = Flask(__name__)


@app.route('/', methods=['POST', 'GET'])
def inicio():
    if request.method == 'POST':
        # Subir el archivo csv
        variable1 = abrir_csv_para_manipular( request.files['archivo_variable1'] )
        variable2 = abrir_csv_para_manipular( request.files['archivo_variable2'] )

        for numero, fila in enumerate(variable1, 1):
                print(f"Línea {numero}: {fila}")


    return render_template('index.html')    


if __name__ == '__main__':
    app.run(debug=True)


def abrir_csv_para_manipular( archivo_csv: "archivo subido a la web" ) -> "archivo_csv_manipulable":
    file = archivo_csv.stream.read().decode('utf-8-sig') # Para leer el archivo csv y interpretarlo como utf-8
    file = csv.reader(io.StringIO(file)) # Para tratarlo como csv
    
    return file
