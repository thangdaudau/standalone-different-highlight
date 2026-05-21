#!/bin/bash

# Tạo thư mục chứa kết quả test nếu chưa có
mkdir -p test_results

echo -e "\n=== STARTING DIFF TOOL INTEGRATION TEST ==="

# 1. Test TXT/MD
# Kết quả sẽ sinh ra: test_results/txt_diff_before.html và test_results/txt_diff_after.html
echo -e "\n[1/3] Testing Markdown/TXT Diff..."


# 2. Test PDF
# Kết quả sẽ sinh ra: test_results/pdf_diff_before.pdf và test_results/pdf_diff_after.pdf
echo -e "\n[2/3] Testing PDF Diff..."
python diff.py "example/Phân tích nghiệp vụ, thiết kế kĩ thuật.docxbefore.pdf" "example/Phân tích nghiệp vụ, thiết kế kĩ thuật.docxafter.pdf" -p test_results/pdf_diff

# 3. Test DOCX
# Kết quả sẽ sinh ra: test_results/docx_diff.docx
echo -e "\n[3/3] Testing DOCX Diff..."


echo -e "\n=== TEST COMPLETED ==="
echo "Kiểm tra kết quả tại thư mục: ./test_results/"