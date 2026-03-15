import io
import os
import tempfile
from typing import List, Dict, Any

from pdfminer.high_level import extract_text
from PIL import Image
import pytesseract
import pandas as pd
import fitz  # PyMuPDF

from .utils import is_pdf, is_image, is_csv


def extract_text_from_pdf(path: str) -> str:
    """Extract text from PDF using pdfminer, with OCR fallback."""
    try:
        return extract_text(path)
    except Exception:
        # If pdfminer fails (e.g., scanned PDF) fall back to image-based OCR per page
        texts = []
        try:
            from pdf2image import convert_from_path
            pages = convert_from_path(path)
            for page in pages:
                texts.append(pytesseract.image_to_string(page))
            return "\n".join(texts)
        except Exception:
            return ""


def extract_images_from_pdf(path: str, output_dir: str = None) -> List[str]:
    """Extract images from PDF and save them to disk. Returns list of image file paths."""
    image_paths = []
    try:
        doc = fitz.open(path)
        if output_dir is None:
            output_dir = tempfile.mkdtemp(prefix="pdf_images_")
        os.makedirs(output_dir, exist_ok=True)
        
        for page_num in range(len(doc)):
            page = doc[page_num]
            image_list = page.get_images()
            
            for img_index, img in enumerate(image_list):
                try:
                    xref = img[0]
                    base_image = doc.extract_image(xref)
                    image_bytes = base_image["image"]
                    image_ext = base_image["ext"]
                    
                    # Save image
                    image_filename = f"page_{page_num+1}_img_{img_index+1}.{image_ext}"
                    image_path = os.path.join(output_dir, image_filename)
                    
                    with open(image_path, "wb") as img_file:
                        img_file.write(image_bytes)
                    
                    image_paths.append(image_path)
                except Exception as e:
                    continue
        
        doc.close()
    except Exception as e:
        pass
    
    return image_paths


def extract_text_from_image(path: str) -> str:
    """Extract text from image using OCR."""
    try:
        img = Image.open(path)
        return pytesseract.image_to_string(img)
    except Exception:
        return ""


def parse_table(path: str) -> pd.DataFrame:
    """Parse CSV or Excel files into pandas DataFrame."""
    try:
        if path.lower().endswith('.csv'):
            return pd.read_csv(path)
        else:
            return pd.read_excel(path, engine='openpyxl')
    except Exception:
        return pd.DataFrame()


def ingest(paths: List[str], extract_pdf_images: bool = True) -> Dict[str, Any]:
    """Ingest a list of file paths and return extracted text blocks, tables, and images.

    Returns dict with keys:
    - texts: list of dicts {path, text, type}
    - tables: list of dicts {path, df}
    - images: list of dicts {path, original_path, page_num, description}
    """
    results = {"texts": [], "tables": [], "images": []}
    temp_image_dir = tempfile.mkdtemp(prefix="report_images_")
    
    for p in paths:
        if is_pdf(p):
            # Extract text
            txt = extract_text_from_pdf(p)
            results["texts"].append({"path": p, "text": txt, "type": "inspection" if "inspection" in p.lower() else "thermal" if "thermal" in p.lower() else "document"})
            
            # Extract images from PDF
            if extract_pdf_images:
                pdf_images = extract_images_from_pdf(p, temp_image_dir)
                for img_path in pdf_images:
                    results["images"].append({
                        "path": img_path,
                        "original_path": p,
                        "page_num": None,  # Could extract from filename
                        "description": f"Image from {os.path.basename(p)}"
                    })
                    
        elif is_image(p):
            # Extract text via OCR
            txt = extract_text_from_image(p)
            results["texts"].append({"path": p, "text": txt, "type": "image"})
            results["images"].append({
                "path": p,
                "original_path": p,
                "page_num": None,
                "description": f"Image: {os.path.basename(p)}"
            })
            
        elif is_csv(p):
            df = parse_table(p)
            if not df.empty:
                results["tables"].append({"path": p, "df": df})
                
        else:
            # Try reading as text
            try:
                with open(p, 'r', encoding='utf-8') as fh:
                    txt = fh.read()
                results["texts"].append({"path": p, "text": txt, "type": "text"})
            except Exception:
                results["texts"].append({"path": p, "text": "", "type": "unknown"})
    
    results["_temp_image_dir"] = temp_image_dir
    return results
