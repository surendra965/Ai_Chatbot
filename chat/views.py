
# chat/views.py
import os, json
from dotenv import load_dotenv
from django.shortcuts import render
from django.http import JsonResponse, HttpResponseBadRequest
from django.views.decorators.csrf import csrf_exempt
from groq import Groq

# Load .env and init Groq client
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")  # or "llama-3.3-70b-versatile"
client = Groq(api_key=GROQ_API_KEY)

def index(request):
    return render(request, "chat/index.html")

def _call_groq(user_message: str) -> str:
    """Call Groq Chat Completions and return the assistant text."""
    try:
        completion = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system",
                 "content": "You are a friendly, concise Django chatbot. Keep answers short."},
                {"role": "user", "content": user_message}
            ],
            temperature=0.6,
            max_completion_tokens=512,
        )
        return completion.choices[0].message.content
    except Exception as e:
        # Log full details server-side AND return a friendly error to the UI
        print("Groq error:", repr(e))
        return f"Error talking to Groq: {e}"

@csrf_exempt
def send_message(request):
    if request.method != "POST":
        return HttpResponseBadRequest("POST required")

    try:
        payload = json.loads(request.body.decode("utf-8"))
    except Exception:
        return JsonResponse({"error": "invalid JSON body"}, status=400)

    user_message = (payload.get("message") or "").strip()
    if not user_message:
        return JsonResponse({"error": "empty message"}, status=400)

    bot_reply = _call_groq(user_message)
    return JsonResponse({"response": bot_reply})
