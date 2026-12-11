Python
import json
import pathlib
import sys
import fitz  # PyMuPDF


def convert_pdf_to_json(pdf_path_str: str, out_dir_str: str) -> None:
    pdf_path = pathlib.Path(pdf_path_str)
    out_dir = pathlib.Path(out_dir_str)
    out_dir.mkdir(parents=True, exist_ok=True)

    doc = fitz.open(pdf_path)
    blocks_out = []
    idx = 1

    for page_num in range(len(doc)):
        page = doc[page_num]
        for b in page.get_text("blocks"):
            x0, y0, x1, y1, text, _, block_type = b
            if block_type != 0:  # 텍스트 블록만 대상
                continue
            cleaned_lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
            if not cleaned_lines:
                continue

            blocks_out.append({
                "id": f"blk-{idx:04d}",
                "page": page_num + 1,
                "raw_text": text.strip(),
                "clean_text": " ".join(cleaned_lines),
                "bbox": [round(x0, 2), round(y0, 2), round(x1, 2), round(y1, 2)],
            })
            idx += 1

    payload = {
        "document_id": pdf_path.stem,
        "source_pdf": pdf_path.as_posix(),
        "page_count": len(doc),
        "blocks": blocks_out,
    }

    out_file = out_dir / f"{pdf_path.stem}.json"
    out_file.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(1)
    convert_pdf_to_json(sys.argv[1], sys.argv[2])
