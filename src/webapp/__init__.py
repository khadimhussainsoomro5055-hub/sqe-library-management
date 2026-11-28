from flask import Flask, render_template
import os


def create_app():
    app = Flask(__name__)
    api_url = os.getenv("LIBRARYHUB_API_URL", "http://127.0.0.1:8080").rstrip("/")

    @app.get("/")
    def index():
        return render_template("index.html", api_base_url=api_url)

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")), debug=False)
