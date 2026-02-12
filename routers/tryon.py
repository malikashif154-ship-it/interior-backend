from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse
from utils.base64_helpers import array_buffer_to_base64
from dotenv import load_dotenv
import os
from google import genai
from google.genai import types
import traceback
import base64

load_dotenv()

router = APIRouter()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("Missing GEMINI_API_KEY in environment variables")

client = genai.Client(api_key=GEMINI_API_KEY)

@router.post("/try-on")
async def try_on(
    place_image: UploadFile = File(...),
    design_type: str = Form(...),
    room_type: str = Form(...),
    style: str = Form(...),
    background_color: str = Form(...),
    foreground_color: str = Form(...),
    instructions: str = Form(""),
):
    try:
        MAX_IMAGE_SIZE_MB = 10
        ALLOWED_MIME_TYPES = {
            "image/jpeg",
            "image/png",
            "image/webp",
            "image/heic",
            "image/heif",
        }

        if place_image.content_type not in ALLOWED_MIME_TYPES:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type for place_image: {place_image.content_type}"
            )

        place_bytes = await place_image.read()
        size_in_mb = len(place_bytes) / (1024 * 1024)
        if size_in_mb > MAX_IMAGE_SIZE_MB:
            raise HTTPException(status_code=400, detail="Image exceeds 10MB size limit")

        place_b64 = array_buffer_to_base64(place_bytes)

        prompt = f"""
        You are a professional AI interior and exterior designer.
        Your task is to redesign a user's uploaded space.

        ### User Input
        - **Design Type:** {design_type}
        - **Room Type:** {room_type}
        - **Style:** {style}
        - **Background Color Preference:** {background_color}
        - **Foreground Color Preference:** {foreground_color}
        - **Instructions:** {instructions}

        ### Objective:
        1. Apply the chosen design style (e.g., {style}) to the uploaded {room_type}.
        2. Enhance the space visually while respecting the structure of the original layout.
        3. Harmonize background/foreground color preferences subtly in the decor.
        4. Produce a **photo-realistic redesign image** and a **short textual description**.
        5. You don't need change any structure of the room, just the design.
        6. The design should be realistic and practical for the user.
        7. The design should be aligned with the user's preferences and instructions.
        8. Also return the cost and time required for the redesign.
        9. Return the cost of design and the in depth description of the design.
        10. Return all colors of the design in hex format.
        11. Return cost of the design in INR and USD.

        Return:
        - A realistic redesigned image of the space.
        - A short caption describing the redesign, highlighting how it aligns with the selected preferences and suggesting improvements.
        """

        contents = [
            prompt,
            types.Part.from_bytes(
                data=place_b64,
                mime_type=place_image.content_type,
            )
        ]

        response = client.models.generate_content(
            model="gemini-2.0-flash-exp-image-generation",
            contents=contents,
            config=types.GenerateContentConfig(
                response_modalities=['TEXT', 'IMAGE']
            )
        )

        image_data = None
        text_response = "No Description available."
        if response.candidates and len(response.candidates) > 0:
            parts = response.candidates[0].content.parts
            if parts:
                for part in parts:
                    if hasattr(part, "inline_data") and part.inline_data:
                        image_data = part.inline_data.data
                        image_mime_type = getattr(part.inline_data, "mime_type", "image/png")
                    elif hasattr(part, "text") and part.text:
                        text_response = part.text

        image_url = None
        if image_data:
            image_base64 = base64.b64encode(image_data).decode("utf-8")
            image_url = f"data:{image_mime_type};base64,{image_base64}"

        return JSONResponse(
            content={
                "image": image_url,
                "text": text_response,
            }
        )

    except Exception as e:
        print(f"Error in /api/try-on endpoint: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal Server Error")