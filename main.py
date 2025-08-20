from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from utils.extract_audio import extract_audio
from utils.transcribe import transcribe_audio
import os
import uuid
from dotenv import load_dotenv
from google import generativeai as genai
from fastapi.middleware.cors import CORSMiddleware

# Load environment variables from .env (for GOOGLE_API_KEY)
load_dotenv()

# Configure Gemini
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# Create FastAPI app
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[""],  # React frontend origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Ensure upload directory exists
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.get("/")
async def root():
    return {"message": "Hello, FastAPI is running!"}

@app.post("/upload/")
async def upload_and_process(
    file: UploadFile = File(...),
    question: str = Form(None)
):
    try:
        # Step 1: Save uploaded video
        video_id = str(uuid.uuid4())
        input_video_path = os.path.join(UPLOAD_DIR, f"{video_id}_{file.filename}")
        with open(input_video_path, "wb") as out_file:
            while chunk := await file.read(20 * 1024 * 1024):
                out_file.write(chunk)

        # Step 2: Extract audio from video
        output_audio_path = os.path.join(UPLOAD_DIR, f"{video_id}.wav")
        result = extract_audio(input_video=input_video_path, output_audio=output_audio_path)

        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["message"])

        # Step 3: Transcribe the audio
        transcription = transcribe_audio(output_audio_path)

        # Step 4: Use Gemini to answer the user's question based on the transcript
        model = genai.GenerativeModel("gemini-2.5-flash")
        prompt = f"""You are a helpful and concise assistant. Use only the information from the transcript to answer the user's question.

Transcript:
\"\"\"
{transcription}
\"\"\"
User's Question: {question}
Answer:"""

        gemini_response = model.generate_content(prompt)

        return {
            "transcript": transcription,
            "answer": gemini_response.text     
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
