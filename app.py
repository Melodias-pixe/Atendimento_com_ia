from flask import Flask, render_template

app = Flask(__name__)
#route for the home page
@app.route("/")
def index():
    #render the index.html template
    return render_template("index.html")

@app.route("/cadastro")
def cadastro():
    #render the cadastro.html template
    return render_template("cadastro.html")

@app.route("/login")
def login():
    #render the login.html template
    return render_template("login.html")

if __name__ == "__main__":
    #run the app in debug mode
    app.run(debug=True)