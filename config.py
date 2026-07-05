import google.generativeai as genai

API_KEY = "AIzaSyDPOnyw8RhQX0lEtgEqNKcIS3Z2j93oP3U"

genai.configure(api_key=API_KEY)

MODEL = genai.GenerativeModel("gemini-2.5-flash")
