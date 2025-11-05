import fitz  # PyMuPDF
import os
from PIL import Image

def pdf_to_images(pdf_path, output_folder="output_images", dpi=200, image_format="JPEG"):
    """
    Converts a PDF file into images (one per page) using PyMuPDF (no Poppler required).
    Outputs JPG images.

    Args:
        pdf_path (str): Path to the PDF file.
        output_folder (str): Directory to save the output images.
        dpi (int): Resolution for image conversion.
        image_format (str): Image format ("JPEG", "PNG", etc.)

    Returns:
        list: Paths of the generated image files.
    """
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")

    os.makedirs(output_folder, exist_ok=True)
    doc = fitz.open(pdf_path)

    image_paths = []
    zoom = dpi / 72  # scaling factor for desired DPI
    matrix = fitz.Matrix(zoom, zoom)

    for i, page in enumerate(doc):
        pix = page.get_pixmap(matrix=matrix)
        image_path = os.path.join(output_folder, f"page_{i+1}.jpg")

        # Convert pixmap to RGB to ensure JPEG compatibility
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        img.save(image_path, format=image_format, quality=95)  # 95 for good quality

        image_paths.append(image_path)

    print(f"✅ Converted {len(image_paths)} page(s) from {pdf_path} to JPG")
    return image_paths


if __name__ == "__main__":
    pdf_file = "example.pdf"  # replace with your PDF path
    result_images = pdf_to_images(pdf_file)
    print("Images saved at:")
    for path in result_images:
        print("  -", path)
