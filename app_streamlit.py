import streamlit as st
import boto3
from PIL import Image, ImageDraw, ImageFont
import requests
from io import BytesIO
import random

DEFAULT_AWS_REGION = "ap-south-1"

# -------------------------------
# Page Configuration
# -------------------------------
st.set_page_config(
    page_title="AI Vision Pro | Object Detection",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        background-color: #f8f9fa;
    }
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        height: 3em;
        background-color: #ff4b4b;
        color: white;
        font-weight: bold;
        border: none;
    }
    .stButton>button:hover {
        background-color: #ff2b2b;
        color: white;
    }
    .stProgress > div > div > div > div {
        background-color: #ff4b4b;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: #f0f2f6;
        border-radius: 5px 5px 0 0;
        gap: 1px;
        padding-top: 10px;
        padding-bottom: 10px;
    }
    .stTabs [aria-selected="true"] {
        background-color: #ff4b4b !important;
        color: white !important;
    }
    </style>
    """, unsafe_allow_html=True)

# -------------------------------
# Session State Initialization
# -------------------------------
if "image" not in st.session_state:
    st.session_state.image = None
if "processed_img" not in st.session_state:
    st.session_state.processed_img = None
if "results" not in st.session_state:
    st.session_state.results = None

def clear_results():
    """Clears the analysis results from session state."""
    st.session_state.processed_img = None
    st.session_state.results = None

# -------------------------------
# AWS client initialization
# -------------------------------
rekognition = None

try:
    # First try secrets (Streamlit Cloud/Production)
    aws_region = st.secrets.get("AWS_REGION", DEFAULT_AWS_REGION)
    aws_access_key_id = st.secrets.get("AWS_ACCESS_KEY_ID")
    aws_secret_access_key = st.secrets.get("AWS_SECRET_ACCESS_KEY")

    if aws_access_key_id and aws_secret_access_key:
        rekognition = boto3.client(
            "rekognition",
            region_name=aws_region,
            aws_access_key_id=aws_access_key_id,
            aws_secret_access_key=aws_secret_access_key
        )
except Exception:
    pass

if rekognition is None:
    try:
        # Fallback to local environment credentials (aws configure / IAM role)
        rekognition = boto3.client("rekognition", region_name=DEFAULT_AWS_REGION)
    except Exception as e:
        st.error(
            "Failed to initialize AWS Rekognition. "
            "Configure AWS credentials in `.streamlit/secrets.toml` or with `aws configure`. "
            f"Details: {e}"
        )

# -------------------------------
# Helper Functions
# -------------------------------

def get_random_image():
    """Fetches a random image from Picsum."""
    try:
        url = f"https://picsum.photos/seed/{random.randint(1, 1000)}/800/600"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return Image.open(BytesIO(response.content)).convert("RGB")
    except Exception as e:
        st.error(f"Failed to fetch random image: {e}")
        return None

def get_color_for_label(label_name):
    """Generates a consistent color for a given label name."""
    random.seed(label_name)
    return (random.randint(50, 255), random.randint(50, 255), random.randint(50, 255))

def detect_labels(image):
    """Detects labels and draws bounding boxes using Amazon Rekognition."""
    if not image:
        return None, []

    if rekognition is None:
        st.error("AWS Rekognition is not configured yet. Add valid AWS credentials and try again.")
        return image, []
        
    buffered = BytesIO()
    image.save(buffered, format="JPEG")

    try:
        response = rekognition.detect_labels(
            Image={'Bytes': buffered.getvalue()},
            MaxLabels=15,
            MinConfidence=70
        )
    except Exception as e:
        st.error(f"Error calling AWS Rekognition: {e}")
        return image, []

    img = image.copy()
    draw = ImageDraw.Draw(img)
    
    # Try to load a font, fallback to default
    try:
        font = ImageFont.truetype("arial.ttf", 22)
    except OSError:
        font = ImageFont.load_default()

    results = []

    for label in response['Labels']:
        name = label['Name']
        confidence = label['Confidence']
        results.append((name, confidence))
        
        # Color for this label
        color = get_color_for_label(name)
        color_hex = '#%02x%02x%02x' % color

        # Draw bounding boxes
        for instance in label.get('Instances', []):
            box = instance['BoundingBox']
            w, h = img.size

            left = box['Left'] * w
            top = box['Top'] * h
            right = left + (box['Width'] * w)
            bottom = top + (box['Height'] * h)

            # Draw the rectangle with specific color
            draw.rectangle([left, top, right, bottom], outline=color_hex, width=5)
            
            # Draw label background
            text = f"{name} {confidence:.1f}%"
            try:
                # getbbox returns (left, top, right, bottom)
                bbox = draw.textbbox((left, top), text, font=font)
                tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
                draw.rectangle([left, top - th - 10, left + tw + 15, top], fill=color_hex)
                draw.text((left + 7, top - th - 8), text, fill="white" if sum(color)/3 < 128 else "black", font=font)
            except Exception:
                # Fallback for older PIL
                draw.rectangle([left, top - 25, left + 150, top], fill=color_hex)
                draw.text((left + 5, top - 25), text, fill="white", font=font)

    return img, results

# -------------------------------
# Sidebar
# -------------------------------
with st.sidebar:
    st.title("⚙️ AI Vision Settings")
    st.info("Experience real-time object detection powered by Amazon Rekognition.")
    
    st.divider()
    st.subheader("💡 Tips:")
    st.markdown("""
    - **Random Image**: Click multiple times for new scenery.
    - **Webcam**: Ensure your room is well-lit for best results.
    - **Confidence**: Only results above 70% are shown.
    """)
    
    st.divider()
    if st.button("🗑️ Reset Application"):
        st.session_state.image = None
        clear_results()
        st.rerun()

   
# -------------------------------
# Main UI
# -------------------------------
st.title("🤖 AI Vision Pro")
st.caption("State-of-the-art Object Detection using Amazon Rekognition")

# Tabs for input methods
tab1, tab2, tab3 = st.tabs(["📤 Upload", "🌐 Random Image", "📷 Webcam"])

with tab1:
    # Use a key for the file uploader to manage its state
    file = st.file_uploader("Choose an image...", type=["jpg", "png", "jpeg"], key="image_uploader")
    if file:
        img = Image.open(file).convert("RGB")
        # Only update if the image is different
        if st.session_state.image is None or st.session_state.image.tobytes() != img.tobytes():
            st.session_state.image = img
            clear_results()

with tab2:
    if st.button("Fetch Random Image 🎲", key="random_btn"):
        with st.spinner("Fetching a high-quality image..."):
            random_img = get_random_image()
            if random_img:
                st.session_state.image = random_img
                clear_results()

with tab3:
    cam_file = st.camera_input("Capture a photo 📸", key="camera_input")
    if cam_file:
        cam_img = Image.open(cam_file).convert("RGB")
        if st.session_state.image is None or st.session_state.image.tobytes() != cam_img.tobytes():
            st.session_state.image = cam_img
            clear_results()

# -------------------------------
# Execution and Results
# -------------------------------
if st.session_state.image:
    st.divider()
    col1, col2 = st.columns([1, 1], gap="large")
    
    with col1:
        st.subheader("🖼️ Selected Image")
        st.image(st.session_state.image, use_container_width=True)
        
        # Analyze Button
        if st.button("🚀 Run AI Analysis", key="analyze_btn"):
            with st.spinner("Analyzing with Amazon Rekognition..."):
                processed_img, results = detect_labels(st.session_state.image)
                st.session_state.processed_img = processed_img
                st.session_state.results = results
                # No need for st.rerun here as the button click will trigger a rerun and show results in col2

    with col2:
        if st.session_state.results is not None:
            st.subheader("🎯 Detection Output")
            st.image(st.session_state.processed_img, use_container_width=True)
            
            st.subheader("📊 Confidence Scores")
            if not st.session_state.results:
                st.info("No objects detected with high confidence.")
            else:
                for name, confidence in st.session_state.results:
                    st.markdown(f"**{name}**")
                    st.progress(int(confidence), text=f"{confidence:.1f}%")
        else:
            st.info("👆 Click the **Run AI Analysis** button to see the results.")

else:
    st.write("") # Spacer
    st.info("👈 Please upload an image or select a method above to get started.")
