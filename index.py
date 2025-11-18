import base64
import io

from flask import Flask, render_template, request
from PIL import Image
from rembg import remove

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

app = Flask(__name__)


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/", methods=["GET", "POST"])
def index():
    error = None
    result_image = None

    if request.method == "POST":
        uploaded_file = request.files.get("image")

        if uploaded_file is None or uploaded_file.filename == "":
            error = "Please upload an image file before submitting."
        elif not allowed_file(uploaded_file.filename):
            error = "Unsupported file type. Use PNG, JPG, JPEG, or WEBP."
        else:
            try:
                file_bytes = uploaded_file.read()
                if not file_bytes:
                    raise ValueError("Empty file content")

                input_image = Image.open(io.BytesIO(file_bytes)).convert("RGBA")
                output_image = remove(input_image)

                buffer = io.BytesIO()
                output_image.save(buffer, format="PNG")
                buffer.seek(0)

                encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
                result_image = f"data:image/png;base64,{encoded}"
            except Exception as exc:  # pragma: no cover - log for debugging
                print(f"[error] background removal failed: {exc}")
                error = "Something went wrong while processing the image. Please try again."

    return render_template("index.html", error=error, result_image=result_image)

