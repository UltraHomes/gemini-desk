import streamlit as st  # Add this import at the top
import google.generativeai as genai
import json

# GET KEY FROM CLOUD SECRETS
# This tells the app: "Don't look here, look in the safe"
API_KEY = st.secrets["GOOGLE_API_KEY"] 
genai.configure(api_key=API_KEY)

def analyze_message(message_text):
    model = genai.GenerativeModel('gemini-1.5-flash')

    prompt = f"""
    You are an AI CRM Assistant. Analyze this incoming customer message:
    "{message_text}"

    Return a purely JSON object with these 4 fields:
    1. "sentiment": (Positive, Neutral, or Negative)
    2. "intent": (Sales, Support, or Complaint)
    3. "reply": (A draft response to the customer)
    4. "lead_score": (A number 1-100)
    
    IMPORTANT: Output ONLY valid JSON. Do not use Markdown code blocks.
    """

    try:
        response = model.generate_content(prompt)
        raw_text = response.text
        
        # --- THE FIX IS HERE ---
        # Clean up the text to remove ```json and ``` if Gemini adds them
        clean_text = raw_text.replace("```json", "").replace("```", "").strip()
        
        return json.loads(clean_text)
    except Exception as e:
        # If it still fails, return a safe fallback so the app doesn't crash
        print(f"Error: {e}")
        return {
            "sentiment": "Error",
            "intent": "Error",
            "reply": "System Error: Could not analyze message.",
            "lead_score": 0
        }