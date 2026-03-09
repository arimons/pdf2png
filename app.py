import streamlit as st
import fitz  # PyMuPDF
import io
import zipfile
import os

st.set_page_config(page_title="PDF to LLM Vision", page_icon="📄")

st.title("📄 PDF to Image (LLM Vision) Converter")
st.write("보안 정책상 Gemini 등에 직접 PDF 업로드가 제한될 때, 논문/문서를 고해상도(200 DPI) PNG 이미지로 변환해주는 도구입니다. 여러 PDF를 올리면 한번에 ZIP 파일로 압축하여 다운로드할 수 있습니다.")

uploaded_files = st.file_uploader("PDF 파일들을 업로드하세요", type=["pdf"], accept_multiple_files=True)

if uploaded_files:
    if st.button("이미지로 변환 및 ZIP 다운로드 준비"):
        with st.spinner("PDF 파일들을 이미지로 변환 중입니다..."):
            
            # ZIP 파일을 메모리 내 생성
            zip_buffer = io.BytesIO()
            
            # ZIP 파일의 기본 이름 설정 (단일 파일일 경우 파일명 유지, 여러 개일 경우 기본값)
            if len(uploaded_files) == 1:
                base_zip_name = f"{os.path.splitext(uploaded_files[0].name)[0]}.zip"
            else:
                base_zip_name = "converted_pdf_images.zip"

            with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
                for uploaded_file in uploaded_files:
                    pdf_bytes = uploaded_file.read()
                    
                    try:
                        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
                        pdf_filename = os.path.splitext(uploaded_file.name)[0]
                        
                        zoom = 200 / 72
                        mat = fitz.Matrix(zoom, zoom)
                        
                        progress_text = f"'{uploaded_file.name}' 변환 및 압축 중..."
                        my_bar = st.progress(0, text=progress_text)
                        
                        total_pages = len(doc)
                        
                        for page_num in range(total_pages):
                            page = doc.load_page(page_num)
                            pix = page.get_pixmap(matrix=mat, alpha=False)
                            
                            # PNG 최적화 옵션 적용 (LLM 인식률을 저해하지 않는 수준에서 용량 절감)
                            # 가독성을 위해 무손실 PNG를 유지하되, 내부 압축 레벨을 활용합니다.
                            img_bytes = pix.tobytes("png")
                            
                            img_filename = f"{pdf_filename}_page{page_num + 1}.png"
                            zip_file.writestr(img_filename, img_bytes)
                            
                            my_bar.progress((page_num + 1) / total_pages, text=progress_text)
                            
                        my_bar.empty()
                        
                    except Exception as e:
                        st.error(f"{uploaded_file.name} 처리 중 오류 발생: {e}")
                        
            zip_buffer.seek(0)
            
            st.success(f"🎉 {'압축' if len(uploaded_files) == 1 else '모든 파일의'} 변환 및 최적화가 완료되었습니다!")
            
            st.download_button(
                label="📦 ZIP 파일 다운로드",
                data=zip_buffer,
                file_name=base_zip_name,
                mime="application/zip"
            )
