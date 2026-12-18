"""
Text to Image

Run on Windows:
    python -m venv txtimg
    txtimg\\Scripts\\activate
    python -m pip install --upgrade pip
    pip install -r requirements.txt
    streamlit run app.py

Image generation uses the Hugging Face Inference API. Create a free Hugging
Face access token and enter it below (or set HF_TOKEN in your environment).
Free inference availability and rate limits depend on Hugging Face capacity.
"""

import io
import os

import streamlit as st
from huggingface_hub import InferenceClient
from huggingface_hub.utils import HfHubHTTPError
from PIL import Image


MODEL_ID = "stabilityai/stable-diffusion-2-1"

st.set_page_config(page_title="Text to Image", page_icon="🎨", layout="centered")
st.title("Text to Image")
st.write("Describe an image and generate it using Hugging Face Inference.")
st.caption(
    "A Hugging Face token is required. Free inference is subject to service "
    "availability and rate limits; this app does not purchase or activate a paid plan."
)

with st.form("image_generation"):
    prompt = st.text_area(
        "Image description",
        placeholder="A small cabin beside a lake at sunrise, soft watercolor style",
        max_chars=1000,
        height=120,
    )
    token = st.text_input(
        "Hugging Face access token",
        value=os.environ.get("HF_TOKEN", ""),
        type="password",
        help="Create a free token at huggingface.co/settings/tokens.",
    )
    submitted = st.form_submit_button("Generate image", type="primary")

if submitted:
    if not prompt.strip():
        st.warning("Enter a description before generating an image.")
    elif not token.strip():
        st.warning(
            "A Hugging Face token is needed to request image generation. "
            "Enter a token above or set the HF_TOKEN environment variable."
        )
    else:
        try:
            client = InferenceClient(model=MODEL_ID, token=token.strip(), timeout=180)
            with st.spinner("Requesting an image. This can take a few minutes..."):
                generated_image = client.text_to_image(
                    prompt.strip(),
                    width=512,
                    height=512,
                    num_inference_steps=25,
                )
            if not isinstance(generated_image, Image.Image):
                st.error("The service did not return a valid image. No image was generated.")
            else:
                generated_image = generated_image.convert("RGB")
                output = io.BytesIO()
                generated_image.save(output, format="PNG")
                image_bytes = output.getvalue()
                st.image(generated_image, caption="Generated image", use_container_width=True)
                st.download_button(
                    "Download PNG",
                    data=image_bytes,
                    file_name="generated_image.png",
                    mime="image/png",
                )
        except (HfHubHTTPError, OSError, RuntimeError, ValueError) as exc:
            st.error(
                "Image generation failed. The model may be unavailable, the token "
                "may lack access, or the free service may be rate-limited. "
                f"No image was generated. Details: {exc}"
            )
