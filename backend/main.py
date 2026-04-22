from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import joblib
import pandas as pd
import re
from urllib.parse import urlparse
from fastapi.middleware.cors import CORSMiddleware

from whitelist import is_whitelisted

app = FastAPI(title="Phishing Shield API")

# Enable CORS so your Vue frontend can talk to this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load the model and the feature list you exported from Jupyter
model = joblib.load('phishing_model_lexical.pkl')
feature_list = joblib.load('lexical_features_list.pkl')

class URLRequest(BaseModel):
    url: str

def extract_lexical_features(url: str):
    parsed_url = urlparse(url)
    # If urlparse fails to find netloc, we manually grab the first part of the path
    domain = parsed_url.netloc if parsed_url.netloc else url.split('/')[0]
    
    feats = {
        'URLLength': len(url),
        'DomainLength': len(domain),
        'IsDomainIP': 1 if re.match(r"^\d{1,3}(\.\d{1,3}){3}$", domain) else 0,
        'NoOfSubDomain': domain.count('.') - (1 if domain.startswith('www.') else 0), 
        'IsHTTPS': 1 if url.startswith('https') else 0,
        'NoOfLettersInURL': sum(c.isalpha() for c in url),
        'NoOfDegitsInURL': sum(c.isdigit() for c in url),
        'NoOfEqualsInURL': url.count('='),
        'NoOfQMarkInURL': url.count('?'),
        'NoOfAmpersandInURL': url.count('&'),
    }
    
    url_len = len(url) if len(url) > 0 else 1
    special_chars = sum(not c.isalnum() for c in url)
    
    feats['NoOfOtherSpecialCharsInURL'] = special_chars - feats['NoOfEqualsInURL'] - feats['NoOfQMarkInURL'] - feats['NoOfAmpersandInURL']
    feats['LetterRatioInURL'] = feats['NoOfLettersInURL'] / url_len
    feats['DegitRatioInURL'] = feats['NoOfDegitsInURL'] / url_len
    feats['SpacialCharRatioInURL'] = special_chars / url_len
    
    feats['HasObfuscation'] = 1 if '%' in url else 0
    feats['NoOfObfuscatedChar'] = url.count('%')
    feats['ObfuscationRatio'] = feats['NoOfObfuscatedChar'] / url_len
    
    df_output = pd.DataFrame([feats])
    
    # Ensure all columns from training exist
    for col in feature_list:
        if col not in df_output.columns:
            df_output[col] = 0.0
            
    df_output = df_output[feature_list] # Force correct order
    
    # DIAGNOSTIC: Print the dictionary to terminal
    print("\n--- Feature Vector ---")
    print(feats)
    
    return df_output


@app.post("/analyze")
async def analyze_url(request: URLRequest):
    # 1. Clean and normalize
    raw_input = request.url.strip().lower()
    
    # 2. LAYER 1: The External Whitelist Guard
    # We call the function from whitelist.py
    if is_whitelisted(raw_input):
        return {
            "url": raw_input if '://' in raw_input else f"https://{raw_input}",
            "is_phishing": False,
            "confidence": 100.0,
            "risk_score": 0.0,
            "label_raw": 1,
            "note": "Verified Trusted Domain (Global Whitelist)"
        }

    # 3. If not whitelisted, prepare URL for the ML Model
    if not raw_input.startswith(('http://', 'https://')):
        processed_url = 'https://' + raw_input
    else:
        processed_url = raw_input
    
    try:
        features_df = extract_lexical_features(processed_url)
        raw_probs = model.predict_proba(features_df)[0] 
        
        # 0 = Phishing, 1 = Legitimate
        phish_prob = float(raw_probs[0])
        
        # --- Nuanced Scaling ---
        # If the model is 100% sure, we keep it high. 
        # If it's leaning, we give it more 'room' to show doubt.
        if 0.4 <= phish_prob <= 0.6:
            risk_score = phish_prob * 100 # Near the middle? Keep it raw.
        elif phish_prob > 0.6:
            # Subtle curve to keep it from hitting 100 too fast
            risk_score = 60 + (phish_prob - 0.6) * 40 
        else:
            risk_score = phish_prob * 60
            
        prediction = 0 if phish_prob > 0.5 else 1
        is_phishing = True if prediction == 0 else False
        
        return {
            "url": processed_url,
            "is_phishing": is_phishing,
            "confidence": round(max(phish_prob, 1 - phish_prob) * 100, 2),
            "risk_score": round(risk_score, 2), # This now feels more like a 'gauge'
            "label_raw": prediction 
        }
    except Exception as e:
        print(f"🔥 Error: {e}")
        raise HTTPException(status_code=500, detail="Analysis engine error.")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)