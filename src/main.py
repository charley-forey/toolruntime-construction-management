from flask import Flask, request, jsonify
import requests
import os
import logging

app = Flask(__name__)

# Configure logging
logging.basicConfig(level=logging.INFO)

# Function to obtain the access token using OAuth 2.0 Client Credentials
def get_access_token(client_id, client_secret):
    token_url = "https://api.procore.com/oauth/token"
    payload = {
        'grant_type': 'client_credentials',
        'client_id': client_id,
        'client_secret': client_secret
    }
    response = requests.post(token_url, data=payload)
    if response.status_code == 200:
        return response.json()['access_token']
    else:
        logging.error(f"Failed to obtain access token: {response.text}")
        return None

@app.route('/rfis', methods=['POST'])
def handle_rfis():
    try:
        # Get the JSON data from the request
        data = request.json
        operation = data.get('operation')
        client_id = data.get('client_id')
        client_secret = data.get('client_secret')
        company_id = data.get('company_id')
        rfi_data = data.get('rfiData')

        # Obtain the access token
        token = get_access_token(client_id, client_secret)
        if not token:
            return jsonify({"error": "Failed to authenticate with Procore"}), 401

        # Headers for API requests
        headers = {
            'Authorization': f"Bearer {token}",
            'Procore-Company-ID': company_id,
            'Content-Type': 'application/json'
        }

        # Handle different operations
        if operation == 'retrieve':
            response = requests.get("https://api.procore.com/vapid/rfis", headers=headers)
        elif operation == 'create':
            response = requests.post("https://api.procore.com/vapid/rfis", headers=headers, json=rfi_data)
        elif operation == 'update':
            rfi_id = rfi_data.get('id')
            url = f"https://api.procore.com/vapid/rfis/{rfi_id}"
            response = requests.put(url, headers=headers, json=rfi_data)
        else:
            return jsonify({"error": "Invalid operation"}), 400

        # Return the response from Procore API
        if response.ok:
            return jsonify(response.json()), response.status_code
        else:
            return jsonify({"error": response.json()}), response.status_code

    except Exception as e:
        logging.error(f"Error handling RFIs: {e}")
        return jsonify({"error": "An error occurred processing the request"}), 500

if __name__ == '__main__':
    # Run the application
    app.run(host='0.0.0.0', port=os.getenv('PORT', 5000))