import os

from . import app


app.run(
    host="127.0.0.1",
    port=int(os.getenv("PORT", "5000")),
    debug=False,
)
