auth_middleware.py

from flask import request, jsonify
import requests
import os
import functools

def get_access_token(client_id, client_secret, company_id):
    token_url = "https://login.procore.com/oauth/token"
    payload = {
        "grant_type": "client_credentials",
        "client_id": client_id,
        "client_secret": client_secret,
        "audience": f"api.procore.com/{company_id}"
    }
    headers = {
        "Content-Type": "application/x-www-form-urlencoded"
    }
    
    response = requests.post(token_url, data=payload, headers=headers)
    if response.status_code == 200:
        return response.json().get("access_token")
    else:
        return None

def verify_oauth_credentials(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        client_id = request.headers.get("client_id")
        client_secret = request.headers.get("client_secret")
        company_id = request.headers.get("company_id")
        
        if not all([client_id, client_secret, company_id]):
            return jsonify({"error": "Missing authentication headers."}), 401
        
        token = get_access_token(client_id, client_secret, company_id)
        
        if token:
            request.headers.environ["Authorization"] = f"Bearer {token}"
            return func(*args, **kwargs)
        else:
            return jsonify({"error": "Invalid client credentials."}), 401
    return wrapper

usage_example.py

from flask import Flask, jsonify

app = Flask(__name__)

@app.route('/rfis', methods=['GET'])
@verify_oauth_credentials
def get_rf_is():
    # Example endpoint after authentication
    return jsonify({"message": "Authenticated access to RFIs"})

if __name__ == "__main__":
    app.run(debug=True)