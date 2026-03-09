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
            
            with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
                for uploaded_file in uploaded_files:
                    # PDF 파일 읽기
                    pdf_bytes = uploaded_file.read()
                    
                    try:
                        # PyMuPDF로 PDF 열기
                        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
                        
                        # 업로드된 파일의 확장자를 제외한 이름 추출
                        pdf_filename = os.path.splitext(uploaded_file.name)[0]
                        
                        # 200 DPI 해상도 적용을 위한 Matrix 생성 (기본 72 DPI)
                        zoom = 200 / 72
                        mat = fitz.Matrix(zoom, zoom)
                        
                        # 프로그레스 바 (파일이 많을 경우 진행 상황 파악)
                        progress_text = f"'{uploaded_file.name}' 변환 중..."
                        my_bar = st.progress(0, text=progress_text)
                        
                        total_pages = len(doc)
                        
                        for page_num in range(total_pages):
                            page = doc.load_page(page_num)
                            # 알파 채널 제거 (배경을 흰색으로 고정)
                            pix = page.get_pixmap(matrix=mat, alpha=False)
                            
                            # PNG 포맷의 바이트 코드로 변환
                            img_bytes = pix.tobytes("png")
                            
                            # ZIP에 들어갈 파일명 생성 (filename_pagenum.png)
                            # 페이지 번호는 1부터 시작하도록 설정
                            img_filename = f"{pdf_filename}_page{page_num + 1}.png"
                            
                            # ZIP 파일에 추가
                            zip_file.writestr(img_filename, img_bytes)
                            
                            # 프로그레스 바 업데이트
                            my_bar.progress((page_num + 1) / total_pages, text=progress_text)
                            
                        # 프로그레스 바 초기화 (다음 파일을 위해)
                        my_bar.empty()
                        
                    except Exception as e:
                        st.error(f"{uploaded_file.name} 처리 중 오류 발생: {e}")
                        
            # 버퍼 포인터를 처음으로 되돌림 (다운로드를 위해 필수)
            zip_buffer.seek(0)
            
            st.success("🎉 모든 파일의 이미지 변환 및 압축이 완료되었습니다!")
            
            st.download_button(
                label="📦 하나의 ZIP 파일로 다운로드",
                data=zip_buffer,
                file_name="converted_pdf_images.zip",
                mime="application/zip"
            )
