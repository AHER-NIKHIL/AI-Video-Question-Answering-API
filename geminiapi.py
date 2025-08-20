from google import genai

client = genai.Client(
    gemini_api = 'AIzaSyColz2oB70imwM-y5lILuL0WFjAE5Q8iEY'
)

response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents="Explain how AI works in a few words",
)

print(response.text)