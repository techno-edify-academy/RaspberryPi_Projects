
from flask import Flask, render_template_string
import RPi.GPIO as GPIO

GPIO.setmode(GPIO.BCM)
LED = 17
GPIO.setup(LED, GPIO.OUT)

app = Flask(__name__)

HTML = """
<html>
<head><title>Smart Home Controller</title></head>
<body>
<h2>Smart Home Dashboard</h2>
<form method="POST">
<button name="led" value="on">LED ON</button>
<button name="led" value="off">LED OFF</button>
</form>
</body></html>
"""

@app.route("/", methods=["GET", "POST"])
def home():
    if "led" in flask.request.form:
        if flask.request.form["led"] == "on":
            GPIO.output(LED, True)
        else:
            GPIO.output(LED, False)
    return render_template_string(HTML)

app.run(host="0.0.0.0", port=5000)
