import base64
import io
from PIL import Image, ImageDraw
import requests
import streamlit as st

# Cấu hình trang
st.set_page_config(
    page_title="Hệ thống AI Chẩn đoán Bệnh lá Cà phê",
    page_icon="☕",
    layout="centered",
)

# Tùy chỉnh CSS giao diện hiện đại, sáng rõ, thân thiện trên mobile & desktop
st.markdown(
    """
    <style>
        /* Nền tổng thể dịu nhẹ */
        .stApp {
            background: linear-gradient(180deg, #f6f9f5 0%, #fcfbf8 100%);
        }

        /* Khối tiêu đề chính */
        .hero-card {
            background: linear-gradient(135deg, #14532d 0%, #166534 55%, #3f2e21 100%);
            color: #ffffff;
            padding: 1.8rem 1.5rem;
            border-radius: 20px;
            text-align: center;
            box-shadow: 0 10px 25px rgba(20, 83, 45, 0.14);
            margin-bottom: 1.5rem;
            border: 1px solid rgba(255, 255, 255, 0.12);
        }
        .hero-badge {
            display: inline-block;
            background: rgba(255, 255, 255, 0.14);
            color: #dcfce7;
            font-size: 0.78rem;
            font-weight: 600;
            letter-spacing: 0.04em;
            padding: 0.28rem 0.75rem;
            border-radius: 999px;
            margin-bottom: 0.75rem;
        }
        .main-title {
            font-size: 2.05rem;
            font-weight: 800;
            line-height: 1.25;
            margin: 0;
            color: #ffffff;
        }
        .hero-subtitle {
            margin-top: 0.65rem;
            margin-bottom: 0;
            font-size: 0.95rem;
            color: #e2e8f0;
        }

        /* Nhóm 2 nút chọn nguồn ảnh */
        .mode-active div.stButton > button {
            background: linear-gradient(135deg, #166534 0%, #15803d 100%) !important;
            color: #ffffff !important;
            border: 2px solid #14532d !important;
            border-radius: 14px !important;
            padding: 0.75rem 0.9rem !important;
            font-weight: 700 !important;
            font-size: 0.98rem !important;
            box-shadow: 0 6px 16px rgba(21, 128, 61, 0.25) !important;
        }
        .mode-inactive div.stButton > button {
            background: #ffffff !important;
            color: #1f2937 !important;
            border: 1.5px solid #cbd5e1 !important;
            border-radius: 14px !important;
            padding: 0.75rem 0.9rem !important;
            font-weight: 600 !important;
            font-size: 0.98rem !important;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.05) !important;
            transition: all 0.15s ease;
        }
        .mode-inactive div.stButton > button:hover {
            border-color: #16a34a !important;
            color: #14532d !important;
            background: #f0fdf4 !important;
        }

        /* Nút chẩn đoán chính */
        div.stButton > button[kind="primary"] {
            background: linear-gradient(90deg, #15803d 0%, #166534 100%);
            color: #ffffff;
            border: none;
            border-radius: 12px;
            padding: 0.7rem 1.2rem;
            font-weight: 700;
            font-size: 1rem;
            box-shadow: 0 6px 16px rgba(21, 128, 61, 0.22);
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }
        div.stButton > button[kind="primary"]:hover {
            transform: translateY(-1px);
            box-shadow: 0 8px 20px rgba(21, 128, 61, 0.3);
        }

        /* Thẻ kết quả */
        .result-card {
            background: #ffffff;
            border-radius: 18px;
            padding: 1.35rem 1.4rem;
            border: 1px solid #e5e7eb;
            box-shadow: 0 8px 24px rgba(15, 23, 42, 0.05);
            margin-top: 1rem;
        }
        .result-label-title {
            font-size: 0.82rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #6b7280;
            font-weight: 700;
            margin-bottom: 0.25rem;
        }
        .result-label-value {
            font-size: 1.35rem;
            font-weight: 800;
            color: #14532d;
            margin-bottom: 0.85rem;
        }
        .advice-box {
            background: #f0fdf4;
            border-left: 4px solid #16a34a;
            padding: 0.9rem 1rem;
            border-radius: 10px;
            color: #1f2937;
            font-size: 0.95rem;
            line-height: 1.5;
            margin-top: 0.75rem;
        }

        /* Chân trang */
        .footer-text {
            text-align: center;
            color: #6b7280;
            font-size: 0.9rem;
            margin-top: 0.75rem;
            padding-bottom: 1.2rem;
        }

        @media (max-width: 600px) {
            .main-title {
                font-size: 1.55rem;
            }
            .hero-card {
                padding: 1.35rem 1rem;
            }
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# Header chính
st.markdown(
    """
    <div class="hero-card">
        <div class="hero-badge">THỊ GIÁC MÁY TÍNH • HỖ TRỢ NÔNG NGHIỆP</div>
        <div class="main-title">☕ HỆ THỐNG AI CHẨN ĐOÁN BỆNH LÁ<br>CÀ PHÊ 🍃</div>
        <p class="hero-subtitle">Tải ảnh hoặc chụp trực tiếp lá cà phê để nhận diện nhanh tình trạng lá và gợi ý xử lý</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Ánh xạ tên nhãn (hỗ trợ cả tên tiếng Anh từ Roboflow lẫn tên tiếng Việt hiển thị)
LABEL_DISPLAY_MAP = {
    "healthy": "Lá khỏe mạnh (Healthy)",
    "rust": "Bệnh rỉ sắt (Rust)",
    "cercospora": "Bệnh đốm mắt cua / Cercospora (Cercospora)",
    "phoma": "Bệnh thán thư / Phoma (Phoma)",
}

ADVICE_MAP = {
    "Lá khỏe mạnh (Healthy)": "Lá xanh tốt, không có dấu hiệu bệnh. Duy trì chăm sóc và theo dõi định kỳ.",
    "Bệnh rỉ sắt (Rust)": "Tỉa bỏ lá bị nhiễm nặng, thông thoáng vườn cây và tham khảo thuốc gốc đồng hoặc triazole theo hướng dẫn kỹ thuật.",
    "Bệnh đốm mắt cua / Cercospora (Cercospora)": "Cân đối đạm - kali, tránh để cây thiếu dinh dưỡng hoặc thừa ẩm kéo dài; loại bỏ lá rụng/bệnh.",
    "Bệnh thán thư / Phoma (Phoma)": "Cắt tỉa cành lá bệnh, cải thiện thoát nước và áp dụng biện pháp phòng trừ phù hợp với giai đoạn sinh trưởng.",
}


def format_label(raw_label: str) -> str:
    if not raw_label:
        return "Không xác định"
    key = raw_label.strip().lower()
    return LABEL_DISPLAY_MAP.get(key, raw_label)


def image_to_base64_jpeg(image: Image.Image) -> str:
    buffer = io.BytesIO()
    image.convert("RGB").save(buffer, format="JPEG", quality=90)
    return base64.b64encode(buffer.getvalue()).decode("utf-8")


def draw_detections(image: Image.Image, predictions: list) -> Image.Image:
    """Vẽ khung bounding box nếu model Roboflow trả về kết quả Object Detection."""
    annotated = image.convert("RGB").copy()
    draw = ImageDraw.Draw(annotated)

    for pred in predictions:
        x = pred.get("x", 0)
        y = pred.get("y", 0)
        w = pred.get("width", 0)
        h = pred.get("height", 0)
        conf = pred.get("confidence", 0) * 100
        raw_cls = pred.get("class", "object")
        label_text = f"{format_label(raw_cls)} ({conf:.1f}%)"

        x1 = x - w / 2
        y1 = y - h / 2
        x2 = x + w / 2
        y2 = y + h / 2

        draw.rectangle([x1, y1, x2, y2], outline="#dc2626", width=3)
        text_y = max(0, y1 - 18)
        draw.text((x1 + 4, text_y), label_text, fill="#dc2626")

    return annotated


def predict_coffee_leaf(image: Image.Image):
    """Gửi ảnh lên Roboflow REST API và trả về kết quả chẩn đoán."""
    api_key = st.secrets.get("ROBOFLOW_API_KEY", "")
    model_id = st.secrets.get("ROBOFLOW_MODEL_ID", "")
    base_url = st.secrets.get("ROBOFLOW_API_URL", "https://detect.roboflow.com").rstrip("/")

    if not api_key or not model_id:
        raise ValueError(
            "Thiếu ROBOFLOW_API_KEY hoặc ROBOFLOW_MODEL_ID trong Streamlit Secrets (.streamlit/secrets.toml)."
        )

    url = f"{base_url}/{model_id}"
    img_b64 = image_to_base64_jpeg(image)

    response = requests.post(
        url,
        params={"api_key": api_key},
        data=img_b64,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        timeout=30,
    )
    response.raise_for_status()
    result = response.json()

    # Trường hợp 1: Model Classification
    if "top" in result and result["top"]:
        label = format_label(result["top"])
        conf_val = 0.0
        preds_dict = result.get("predictions", {})
        if isinstance(preds_dict, dict) and result["top"] in preds_dict:
            conf_val = float(preds_dict[result["top"]].get("confidence", 0.0)) * 100
        return {
            "label": label,
            "confidence": round(conf_val, 2),
            "advice": ADVICE_MAP.get(label, "Cần kiểm tra thêm thực tế trên vườn cà phê."),
            "annotated_image": None,
        }

    # Trường hợp 2: Model Object Detection
    detections = result.get("predictions", [])
    if isinstance(detections, list) and len(detections) > 0:
        best = max(detections, key=lambda item: item.get("confidence", 0.0))
        label = format_label(best.get("class", "Không xác định"))
        confidence = round(float(best.get("confidence", 0.0)) * 100, 2)
        annotated_img = draw_detections(image, detections)
        return {
            "label": label,
            "confidence": confidence,
            "advice": ADVICE_MAP.get(label, "Cần kiểm tra thêm thực tế trên vườn cà phê."),
            "annotated_image": annotated_img,
        }

    # Không phát hiện nhãn rõ ràng
    return {
        "label": "Chưa nhận diện được rõ bệnh trên lá",
        "confidence": 0.0,
        "advice": "Thử chụp ảnh lá cà phê rõ nét hơn, đủ ánh sáng và đưa gần mặt lá hơn.",
        "annotated_image": None,
    }


# Khởi tạo chế độ chọn ảnh mặc định
if "input_mode" not in st.session_state:
    st.session_state["input_mode"] = "upload"

col_btn1, col_btn2 = st.columns(2, gap="small")

with col_btn1:
    is_upload = st.session_state["input_mode"] == "upload"
    st.markdown(
        f'<div class="{"mode-active" if is_upload else "mode-inactive"}">',
        unsafe_allow_html=True,
    )
    if st.button("📂 Tải ảnh từ thiết bị", use_container_width=True, key="btn_upload_mode"):
        st.session_state["input_mode"] = "upload"
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

with col_btn2:
    is_camera = st.session_state["input_mode"] == "camera"
    st.markdown(
        f'<div class="{"mode-active" if is_camera else "mode-inactive"}">',
        unsafe_allow_html=True,
    )
    if st.button("📸 Chụp ảnh bằng Camera", use_container_width=True, key="btn_camera_mode"):
        st.session_state["input_mode"] = "camera"
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)

selected_image = None

if st.session_state["input_mode"] == "upload":
    uploaded_file = st.file_uploader(
        "Chọn tệp ảnh lá cà phê (JPG, PNG)",
        type=["jpg", "jpeg", "png"],
    )
    if uploaded_file is not None:
        selected_image = Image.open(uploaded_file)
else:
    camera_photo = st.camera_input("Chụp ảnh lá cà phê trực tiếp")
    if camera_photo is not None:
        selected_image = Image.open(camera_photo)

# Hiển thị ảnh và chạy chẩn đoán khi có ảnh
if selected_image is not None:
    st.image(selected_image, caption="Ảnh lá cà phê đã chọn", use_container_width=True)

    if st.button("🔍 Chẩn đoán ngay", type="primary", use_container_width=True):
        with st.spinner("Đang phân tích hình ảnh bằng AI..."):
            try:
                result = predict_coffee_leaf(selected_image)

                if result.get("annotated_image") is not None:
                    st.image(
                        result["annotated_image"],
                        caption="Ảnh đã khoanh vùng nhận diện từ Roboflow",
                        use_container_width=True,
                    )

                conf_clamped = max(0.0, min(100.0, float(result["confidence"])))

                st.markdown(
                    f"""
                    <div class="result-card">
                        <div class="result-label-title">Kết quả chẩn đoán</div>
                        <div class="result-label-value">{result['label']}</div>
                        <div class="advice-box">
                            <strong>💡 Khuyến nghị chăm sóc:</strong><br>
                            {result['advice']}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                st.markdown("<br>", unsafe_allow_html=True)
                st.metric("Độ tin cậy dự đoán", f"{result['confidence']}%")
                st.progress(conf_clamped / 100.0)

                if conf_clamped < 60.0:
                    st.warning(
                        "Độ tin cậy còn thấp — nên chụp lại ảnh rõ nét hơn, đủ sáng và cận cảnh vùng lá cần kiểm tra."
                    )

            except Exception as e:
                st.error(f"Lỗi khi gọi Roboflow: {e}")
else:
    st.caption("Hãy chọn ảnh từ thiết bị hoặc bật camera để bắt đầu chẩn đoán.")

# Đường kẻ ngang và chân trang
st.markdown("<hr style='margin-top: 2.5rem; margin-bottom: 0.5rem;'>", unsafe_allow_html=True)
st.markdown(
    '<div class="footer-text">Dự án Nghiên cứu Khoa học Kỹ thuật - Nhóm Nghiên cứu AI Trường THCS&THPT Đạ Sar</div>',
    unsafe_allow_html=True,
)