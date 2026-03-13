
import google.generativeai as genai

GEMINI_API_KEY = "AIzaSyCWWT57q5IXYX8RabuHO0a2AS4PBW7zAvw"

def configure_gemini():
    genai.configure(api_key=GEMINI_API_KEY)