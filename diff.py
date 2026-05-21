import sys
import argparse
import difflib
import unicodedata
import re
from pathlib import Path

def txt_diff(before_path, after_path, out_before="diff_before.html", out_after="diff_after.html"):
    print(f"[TXT] Đang so sánh {before_path} và {after_path} -> Xuất 2 file HTML (Inline Highlight Github Style)...")
    try:
        with open(before_path, 'r', encoding='utf-8') as f1, open(after_path, 'r', encoding='utf-8') as f2:
            lines1 = [unicodedata.normalize('NFKC', line) for line in f1.readlines()]
            lines2 = [unicodedata.normalize('NFKC', line) for line in f2.readlines()]

        diff = list(difflib.ndiff(lines1, lines2))
        
        # Style Dark Mode chuẩn Github
        css = """
        body { font-family: monospace; line-height: 1.5; padding: 20px; background: #0d1117; color: #c9d1d9; }
        div { white-space: pre-wrap; word-wrap: break-word; }
        .del { background-color: #3f1313; display: block; margin: 0; padding: 2px 4px; }
        .hl-del { background-color: #8a2525; color: #ffffff; font-weight: bold; }
        .add { background-color: #1a3b22; display: block; margin: 0; padding: 2px 4px; }
        .hl-add { background-color: #2b6a32; color: #ffffff; font-weight: bold; }
        """
        html_before = [f"<html><head><style>{css}</style></head><body>"]
        html_after = [f"<html><head><style>{css}</style></head><body>"]

        def apply_marks(content, marks, class_name):
            """
            Hàm rà soát từng ký tự. Nếu trúng tọa độ đánh dấu từ dòng '?', bọc nó bằng span đậm màu.
            """
            res = []
            in_span = False
            for idx, char in enumerate(content):
                # Ngắt thẻ span ngay trước khi xuống dòng để HTML không bị vỡ cấu trúc
                if char in ('\r', '\n'):
                    if in_span:
                        res.append("</span>")
                        in_span = False
                    res.append(char)
                    continue
                    
                mark = marks[idx] if idx < len(marks) else ' '
                if mark in ('^', '-', '+'):
                    if not in_span:
                        res.append(f"<span class='{class_name}'>")
                        in_span = True
                else:
                    if in_span:
                        res.append("</span>")
                        in_span = False
                
                # HTML Escaping an toàn
                if char == '&': res.append('&amp;')
                elif char == '<': res.append('&lt;')
                elif char == '>': res.append('&gt;')
                else: res.append(char)
                
            if in_span:
                res.append("</span>")
            return "".join(res)

        i = 0
        while i < len(diff):
            line = diff[i]
            status = line[:2]
            content = line[2:]
            
            if status == '  ':
                content_esc = content.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                html_before.append(f"<div>  {content_esc}</div>")
                html_after.append(f"<div>  {content_esc}</div>")
                i += 1
                
            elif status == '- ':
                # Dò xem dòng tiếp theo có phải là dòng chỉ báo tọa độ '?' không
                if i + 1 < len(diff) and diff[i+1].startswith('? '):
                    marks = diff[i+1][2:]
                    marked_html = apply_marks(content, marks, "hl-del")
                    html_before.append(f"<div class='del'>- {marked_html}</div>")
                    i += 2  # Nhảy cóc qua dòng '?'
                else:
                    content_esc = content.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                    html_before.append(f"<div class='del'>- {content_esc}</div>")
                    i += 1
                    
            elif status == '+ ':
                if i + 1 < len(diff) and diff[i+1].startswith('? '):
                    marks = diff[i+1][2:]
                    marked_html = apply_marks(content, marks, "hl-add")
                    html_after.append(f"<div class='add'>+ {marked_html}</div>")
                    i += 2  # Nhảy cóc qua dòng '?'
                else:
                    content_esc = content.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                    html_after.append(f"<div class='add'>+ {content_esc}</div>")
                    i += 1
            else:
                i += 1

        html_before.append("</body></html>")
        html_after.append("</body></html>")

        with open(out_before, 'w', encoding='utf-8') as f:
            f.write("".join(html_before))
        with open(out_after, 'w', encoding='utf-8') as f:
            f.write("".join(html_after))

        print(f"[SUCCESS] Đã lưu 2 file HTML vào thư mục test_results/.")
    except Exception as e:
        print(f"[ERROR] Lỗi khi diff TXT: {e}", file=sys.stderr)


def pdf_diff(before_path, after_path, out_before="diff_before.pdf", out_after="diff_after.pdf"):
    print(f"[PDF] Đang so sánh {before_path} và {after_path} (Thuật toán Char-Stream Mapping)...")
    try:
        import fitz
    except ImportError:
        print("[ERROR] Thiếu PyMuPDF. Cài đặt: pip install PyMuPDF", file=sys.stderr)
        sys.exit(1)

    try:
        doc_before = fitz.open(before_path)
        doc_after = fitz.open(after_path)

        def get_clean_char_stream(doc):
            """
            Nghiền nát toàn bộ text thành 1 chuỗi ký tự liên tục để tránh lỗi Tokenization của PDF.
            """
            words_data = []
            char_stream = []
            char_to_word_idx = []
            
            for page_num, page in enumerate(doc):
                for w in page.get_text("words"):
                    word_idx = len(words_data)
                    raw_text = w[4]
                    
                    words_data.append({
                        "page": page_num,
                        "rect": fitz.Rect(w[:4]),
                        "text": raw_text
                    })
                    
                    # Cạo sạch mọi loại khoảng trắng và ký tự tàng hình (Zero-width)
                    clean = re.sub(r'[\s\u200b\u200c\u200d\ufeff\xad]+', '', raw_text)
                    # Đồng nhất bảng mã và đập về chữ thường
                    clean = unicodedata.normalize('NFKC', clean).lower()
                    
                    for char in clean:
                        char_stream.append(char)
                        char_to_word_idx.append(word_idx)
                        
            return "".join(char_stream), char_to_word_idx, words_data

        stream_before, map_before, words_before = get_clean_char_stream(doc_before)
        stream_after, map_after, words_after = get_clean_char_stream(doc_after)

        # Diff trên chuỗi text khổng lồ
        matcher = difflib.SequenceMatcher(None, stream_before, stream_after)
        
        highlight_before_idx = set()
        highlight_after_idx = set()

        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag in ('replace', 'delete'):
                # Tra ngược index của chuỗi về index của ô vuông tọa độ (bản cũ)
                for i in range(i1, i2):
                    highlight_before_idx.add(map_before[i])
                    
            if tag in ('replace', 'insert'):
                # Tra ngược index của chuỗi về index của ô vuông tọa độ (bản mới)
                for j in range(j1, j2):
                    highlight_after_idx.add(map_after[j])

        # Tô màu tập trung 1 lần cho bản cũ (Đỏ)
        for idx in highlight_before_idx:
            item = words_before[idx]
            page = doc_before[item["page"]]
            shape = page.new_shape()
            shape.draw_rect(item["rect"])
            shape.finish(
                color=None,
                fill=(1, 0, 0),
                fill_opacity=0.25
            )
            shape.commit()

        # Tô màu tập trung 1 lần cho bản mới (Xanh)
        for idx in highlight_after_idx:
            item = words_after[idx]
            page = doc_after[item["page"]]
            shape = page.new_shape()
            shape.draw_rect(item["rect"])
            shape.finish(
                color=None,
                fill=(0, 1, 0),
                fill_opacity=0.25
            )
            shape.commit()


        doc_before.save(out_before)
        doc_after.save(out_after)
        
        print("[SUCCESS] Đã lưu 2 file PDF (Char-Stream Mapping chạy thành công) vào thư mục test_results/.")
    except Exception as e:
        print(f"[ERROR] Lỗi khi diff PDF bằng PyMuPDF: {e}", file=sys.stderr)


def docx_diff(before_path, after_path, output_path="diff_result.docx"):
    try:
        from python_redlines.engines import XmlPowerToolsEngine
    except ImportError:
        print("[ERROR] Thiếu thư viện python-redlines. Chạy: pip install python-redlines", file=sys.stderr)
        sys.exit(1)

    print(f"[DOCX] Đang so sánh {before_path} và {after_path}...")
    try:
        engine = XmlPowerToolsEngine()
        before_bytes = Path(before_path).read_bytes()
        after_bytes = Path(after_path).read_bytes()

        redline_output, _, stderr = engine.run_redline("DiffTool", before_bytes, after_bytes)

        if stderr:
            print(f"[WARNING] Engine có cảnh báo: {stderr}")

        with open(output_path, "wb") as f:
            f.write(redline_output)
        print(f"[SUCCESS] Đã lưu DOCX Track Changes vào thư mục test_results/")
    except Exception as e:
        print(f"[ERROR] Lỗi khi diff DOCX: {e}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description="CLI Tool so sánh file đa định dạng (TXT, PDF, DOCX)")
    parser.add_argument("before", help="Đường dẫn file gốc")
    parser.add_argument("after", help="Đường dẫn file đã sửa đổi")
    parser.add_argument("-p", "--prefix", default="diff_result", help="Tiền tố tên file output (Mặc định: diff_result)")
    
    args = parser.parse_args()

    before_ext = Path(args.before).suffix.lower()
    after_ext = Path(args.after).suffix.lower()

    if before_ext != after_ext:
        print("[ERROR] Hai file phải cùng định dạng!", file=sys.stderr)
        sys.exit(1)

    if not Path(args.before).is_file() or not Path(args.after).is_file():
        print("[ERROR] File không tồn tại!", file=sys.stderr)
        sys.exit(1)

    if before_ext in ['.txt', '.md']:
        txt_diff(args.before, args.after, f"{args.prefix}_before.html", f"{args.prefix}_after.html")
    elif before_ext == '.pdf':
        pdf_diff(args.before, args.after, f"{args.prefix}_before.pdf", f"{args.prefix}_after.pdf")
    elif before_ext == '.docx':
        docx_diff(args.before, args.after, f"{args.prefix}.docx")
    else:
        print(f"[ERROR] Định dạng {before_ext} chưa hỗ trợ.", file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()