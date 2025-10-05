from flask import Flask, render_template, request
import ipaddress
import math

app = Flask(__name__)

def calcular_prefijo(hosts_requeridos: int) -> int:
    """Calcula el prefijo más adecuado para la cantidad de hosts."""
    for i in range(32, 0, -1):
        hosts_disponibles = (2 ** (32 - i)) - 2
        if hosts_disponibles >= hosts_requeridos:
            return i
    return 32

@app.route("/", methods=["GET", "POST"])
def index():
    resultado = None
    error = None

    if request.method == "POST":
        ip_base = request.form.get("ip_base", "").strip()
        hosts_input = request.form.get("hosts_requeridos", "").strip()

        if not ip_base or not hosts_input:
            error = "Debe ingresar la IP base y la cantidad de hosts."
        else:
            try:
                hosts_requeridos = int(hosts_input)
                if hosts_requeridos <= 0:
                    raise ValueError("La cantidad de hosts debe ser mayor que cero.")

                prefijo = calcular_prefijo(hosts_requeridos)
                red = ipaddress.ip_network(f"{ip_base}/{prefijo}", strict=False)

                hosts_disponibles = red.num_addresses - 2 if prefijo < 31 else red.num_addresses
                primera, ultima = list(red.hosts())[0], list(red.hosts())[-1]
                gateway = primera

                resultado = {
                    "ip_red": str(red.network_address),
                    "broadcast": str(red.broadcast_address),
                    "prefijo": prefijo,
                    "mascara": str(red.netmask),
                    "rango": f"{primera} - {ultima}",
                    "hosts_disponibles": hosts_disponibles,
                    "gateway": str(gateway)
                }
            except Exception as e:
                error = f"Error: {e}"

    return render_template("index.html", resultado=resultado, error=error)

if __name__ == "__main__":
    app.run(debug=True)
