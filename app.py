import numpy as np
from PIL import Image
import streamlit as st
import tensorflow as tf

# Cấu hình trang
st.set_page_config(
    page_title="Hệ thống AI Chẩn đoán Bệnh lá Cà phê",
    page_icon="☕",
    layout="centered",
)

# Tùy chỉnh CSS để căn giữa tiêu đề và chân trang giống ảnh mẫu
st.markdown(
    """
    <style>
        .main-title {
            text-align: center;
            font-size: 2.3rem;
            font-weight: 800;
            line-height: 1.25;
            margin-top: 0.5rem;
            margin-bottom: 1.5rem;
            color: #1f2937;
        }
        .footer-text {
            text-align: center;
            color: #6b7280;
            font-size: 0.92rem;
            margin-top: 1rem;
            padding-bottom: 1rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# Tiêu đề chính
st.markdown(
    '<div class="main-title">☕ HỆ THỐNG AI CHẨN ĐOÁN BỆNH LÁ<br>CÀ PHÊ 🍃</div>',
    unsafe_allow_html=True,
)

# Danh sách nhãn bệnh (thay đổi theo đúng thứ tự output của model bạn train)
CLASS_NAMES = [
    "Lá khỏe mạnh (Healthy)",
    "Bệnh rỉ sắt (Rust)",
    "Bệnh đốm mắt cua / Cercospora (Cercospora)",
    "Bệnh thán thư / Phoma (Phoma)",
]

ADVICE_MAP = {
    "Lá khỏe mạnh (Healthy)": "Lá xanh tốt, không có dấu hiệu bệnh. Duy trì chăm sóc và theo dõi định kỳ.",
    "Bệnh rỉ sắt (Rust)": "Tỉa bỏ lá bị nhiễm nặng, thông thoáng vườn cây và tham khảo thuốc gốc đồng hoặc triazole theo hướng dẫn kỹ thuật.",
    "Bệnh đốm mắt cua / Cercospora (Cercospora)": "Cân đối đạm - kali, tránh để cây thiếu dinh dưỡng hoặc thừa ẩm kéo dài; loại bỏ lá rụng/bệnh.",
    "Bệnh thán thư / Phoma (Phoma)": "Cắt tỉa cành lá bệnh, cải thiện thoát nước và áp dụng biện pháp phòng trừ phù hợp với giai đoạn sinh trưởng.",
}


@st.cache_resource
def load_model(model_path: str = "coffee_leaf_model.keras"):
    return tf.keras.models.load_model(model_path)


def predict_coffee_leaf(image: Image.Image):
    model = load_model()

    # Kích thước đầu vào (ví dụ 224x224 - sửa lại nếu model của bạn dùng kích thước khác)
    img_size = (224, 224)
    img_rgb = image.convert("RGB").resize(img_size)

    # Nếu model đã có lớp Rescaling bên trong thì bỏ chia 255.0
    arr = np.array(img_rgb, dtype=np.float32) / 255.0
    batch = np.expand_dims(arr, axis=0)

    preds = model.predict(batch, verbose=0)[0]
    idx = int(np.argmax(preds))
    label = CLASS_NAMES[idx] if idx < len(CLASS_NAMES) else f"Lớp {idx}"
    confidence = round(float(preds[idx]) * 100, 2)

    return {
        "label": label,
        "confidence": confidence,
        "advice": ADVICE_MAP.get(label, "Cần kiểm tra thêm thực tế trên vườn cà phê."),
    }


# Hai tab chọn nguồn ảnh
tab1, tab2 = st.tabs(["📂 Tải ảnh từ thiết bị", "📸 Chụp ảnh bằng Camera"])

selected_image = None

with tab1:
    uploaded_file = st.file_uploader(
        "Chọn tệp ảnh lá cà phê (JPG, PNG)",
        type=["jpg", "jpeg", "png"],
    )
    if uploaded_file is not None:
        selected_image = Image.open(uploaded_file)

with tab2:
    camera_photo = st.camera_input("Chụp ảnh lá cà phê trực tiếp")
    if camera_photo is not None:
        selected_image = Image.open(camera_photo)

# Hiển thị ảnh và chạy chẩn đoán khi có ảnh
if selected_image is not None:
    st.image(selected_image, caption="Ảnh lá cà phê đã chọn", use_container_width=True)

    if st.button("🔍 Chẩn đoán ngay", type="primary", use_container_width=True):
        with st.spinner("Đang phân tích hình ảnh bằng AI..."):
            result = predict_coffee_leaf(selected_image)

        st.success(f"**Kết quả chẩn đoán:** {result['label']}")
        st.metric("Độ tin cậy", f"{result['confidence']}%")
        st.info(f"**Khuyến nghị:** {result['advice']}")

# Đường kẻ ngang và chân trang
st.markdown("<hr style='margin-top: 2.5rem; margin-bottom: 0.5rem;'>", unsafe_allow_html=True)
st.markdown(
    '<div class="footer-text">Dự án Nghiên cứu Khoa học Kỹ thuật - Nhóm Nghiên cứu AI Trường THCS&THPT Đạ Sar</div>',
    unsafe_allow_html=True,
)