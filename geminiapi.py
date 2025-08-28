from google import genai
from dotenv import load_dotenv
load_dotenv()
client = genai.Client(
    gemini_api =("GEMINI_API_KEY")
)

response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents="Explain how AI works in a few words",
)

print(response.text)