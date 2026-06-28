from google import genai

client = genai.Client(api_key="AIzaSyBSiNUaGlVtviX7g_04k39rC_Fo9jatCYI")

response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents="Say hello."
)

print(response.text)