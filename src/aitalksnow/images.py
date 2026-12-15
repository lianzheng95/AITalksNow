from __future__ import annotations

from pathlib import Path


def extract_pdf_images(pdf_path: str | Path, output_dir: str | Path, max_images: int = 8) -> list[Path]:
    """Extract embedded PDF images when PyMuPDF is available.

    This is a helper for original-paper-image workflows. It intentionally keeps
    extraction conservative: embedded images are dumped as-is, and the author
    still needs to select the useful architecture/result figures.
    """

    try:
        import fitz  # type: ignore
    except ImportError as exc:
        raise RuntimeError("PyMuPDF is required for PDF image extraction: python3 -m pip install pymupdf") from exc

    pdf = fitz.open(str(pdf_path))
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    saved: list[Path] = []

    for page_index in range(len(pdf)):
        page = pdf[page_index]
        for image_index, image in enumerate(page.get_images(full=True), start=1):
            if len(saved) >= max_images:
                return saved
            xref = image[0]
            extracted = pdf.extract_image(xref)
            ext = extracted.get("ext", "png")
            data = extracted["image"]
            output = out_dir / f"page-{page_index + 1:02d}-image-{image_index:02d}.{ext}"
            output.write_bytes(data)
            saved.append(output)

    return saved
