from flask import Flask, render_template

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")
@app.route("/file", methods=['POST'])
def file():
    return render_template("file.html")
app.run(debug=True)