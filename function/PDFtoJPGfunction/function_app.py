import azure.functions as func
import base64
import fitz  # PyMuPDF
import io
import zipfile
from PIL import Image

app = func.FunctionApp()

@app.function_name(name="PdfToJpgFunction")
@app.route(route="convert", methods=["POST"], auth_level=func.AuthLevel.FUNCTION)
def pdf_to_jpg(req: func.HttpRequest) -> func.HttpResponse:
    """
    Converts a PDF (sent as Base64 or uploaded file) into JPG images.
    Returns a single JPG or ZIP of multiple JPGs.
    """

    try:
        pdf_bytes = None

        # Try multipart upload first
        if req.files:
            file = req.files.get("file")
            if file:
                pdf_bytes = file.read()

        # Try JSON Base64 if not multipart
        if pdf_bytes is None:
            try:
                data = req.get_json()
                if "pdf_base64" in data:
                    pdf_bytes = base64.b64decode(data["pdf_base64"])
            except Exception:
                pass

        if pdf_bytes is None:
            return func.HttpResponse(
                "❌ Please send a PDF file as 'file' (multipart/form-data) or 'pdf_base64' in JSON.",
                status_code=400,
            )

        # Open PDF from memory
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")

        output_images = []
        zoom = 2  # 144 DPI (2x standard 72 DPI)
        matrix = fitz.Matrix(zoom, zoom)

        for i, page in enumerate(doc):
            pix = page.get_pixmap(matrix=matrix)
            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

            img_buffer = io.BytesIO()
            img.save(img_buffer, format="JPEG", quality=95)
            output_images.append((f"page_{i+1}.jpg", img_buffer.getvalue()))

        # Return single image or ZIP
        if len(output_images) == 1:
            filename, img_data = output_images[0]
            return func.HttpResponse(
                body=img_data,
                status_code=200,
                mimetype="image/jpeg",
                headers={"Content-Disposition": f"attachment; filename={filename}"}
            )

        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
            for filename, img_data in output_images:
                zf.writestr(filename, img_data)
        zip_buffer.seek(0)

        return func.HttpResponse(
            body=zip_buffer.getvalue(),
            status_code=200,
            mimetype="application/zip",
            headers={"Content-Disposition": "attachment; filename=converted_images.zip"}
        )

    except Exception as e:
        return func.HttpResponse(f"Error: {str(e)}", status_code=500)