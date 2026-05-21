from flask import Flask, request, jsonify
import requests
from datetime import datetime
import base64
import json

app = Flask(__name__)

# ===== CONFIGURATION =====
API_KEY = "mafu"
EXTERNAL_API_URL = "https://mafuuuu-info-api.vercel.app/mafu-info"

# ===== ENCRYPTED DATA =====
_enc_credit = "eyJkZXZlbG9wZXIiOiJAbWFoZnVqX29mZmNpYWxfMTQzQGV4dWNvZHIiLCJtYWluX2NoYW5uZWwiOiJAbWFoZnVqX29mZmNpYWwiLCJhcGlfY2hhbm5lbDEiOiJAbWFmdWFwaXMiLCJhcGlfY2hhbm5lbDIiOiJAZXh1Y29kZXgiLCJhcGlfbmFtZSI6IkZyZWUgRmlyZSBSZWdpb24gSW5mbyBBUEkiLCJ2ZXJzaW9uIjoiMy4wLjAiLCJsYXN0X3VwZGF0ZWQiOiIyMDI2LTA0LTE4In0="
_enc_welcome = "V2VsY29tZSB0byBNQUZVeEVYVSBSZWdpb24gSW5mbyBBUEk="

def _decode_credit():
    """Decode credit information"""
    return json.loads(base64.b64decode(_enc_credit).decode('utf-8'))

def _decode_welcome():
    """Decode welcome message"""
    return base64.b64decode(_enc_welcome).decode('utf-8')

# Decode at runtime
CREDIT_INFO = _decode_credit()
WELCOME_MESSAGE = _decode_welcome()

@app.route('/mafu-region', methods=['GET'])
def mafu_region():
    # Get parameters
    uid = request.args.get('uid')
    key = request.args.get('key')
    
    # Validate API key
    if key != API_KEY:
        return jsonify({
            "credit": CREDIT_INFO,
            "status": "error",
            "message": "Invalid API key. Use key=mafu"
        }), 401
    
    # Validate UID
    if not uid:
        return jsonify({
            "credit": CREDIT_INFO,
            "status": "error",
            "message": "UID parameter is required"
        }), 400
    
    try:
        # Fetch data from external API
        response = requests.get(f"{EXTERNAL_API_URL}?uid={uid}", timeout=10)
        
        if response.status_code != 200:
            return jsonify({
                "credit": CREDIT_INFO,
                "status": "error",
                "message": f"External API returned status {response.status_code}",
                "uid": uid,
                "timestamp": datetime.now().isoformat()
            }), response.status_code
        
        data = response.json()
        
        # Check if external API returned an error
        if data.get('status') == 'error':
            return jsonify({
                "credit": CREDIT_INFO,
                "status": "error",
                "message": data.get('message', 'Unknown error from external API'),
                "uid": uid,
                "timestamp": datetime.now().isoformat()
            }), 404
        
        # Extract required information from nested basicInfo
        basic = data.get('basicInfo', {})
        nickname = basic.get('nickname', 'N/A')
        account_id = basic.get('accountId', uid)
        region = basic.get('region', 'N/A')
        level = basic.get('level', 'N/A')
        
        # Build response with credit first and only real-time data
        result = {
            "credit": CREDIT_INFO,
            "status": "success",
            "data": {
                "uid": account_id,
                "nickname": nickname,
                "region": region,
                "level": level
            },
            "timestamp": datetime.now().isoformat()
        }
        
        return jsonify(result), 200
        
    except requests.exceptions.Timeout:
        return jsonify({
            "credit": CREDIT_INFO,
            "status": "error",
            "message": "External API request timed out",
            "uid": uid,
            "timestamp": datetime.now().isoformat()
        }), 504
        
    except requests.exceptions.RequestException as e:
        return jsonify({
            "credit": CREDIT_INFO,
            "status": "error",
            "message": f"Failed to fetch data: {str(e)}",
            "uid": uid,
            "timestamp": datetime.now().isoformat()
        }), 503
        
    except Exception as e:
        return jsonify({
            "credit": CREDIT_INFO,
            "status": "error",
            "message": f"Internal server error: {str(e)}",
            "uid": uid,
            "timestamp": datetime.now().isoformat()
        }), 500


@app.route('/', methods=['GET'])
def home():
    """Home route with API documentation"""
    return jsonify({
        "credit": CREDIT_INFO,
        "status": "success",
        "message": WELCOME_MESSAGE,
        "usage": {
            "endpoint": "/mafu-region",
            "method": "GET",
            "parameters": {
                "uid": "Free Fire Player UID (required)",
                "key": "API Key - must be 'mafu' (required)"
            },
            "example": "/mafu-region?uid=123456789&key=mafu"
        },
        "response_fields": [
            "credit - API credit information",
            "status - success or error",
            "data.uid - Real player account ID",
            "data.nickname - Real player nickname",
            "data.region - Real player region",
            "data.level - Real player level",
            "timestamp - Request timestamp"
        ],
        "note": "All data is real-time from Free Fire servers via basicInfo"
    }), 200


@app.errorhandler(404)
def not_found(e):
    return jsonify({
        "credit": CREDIT_INFO,
        "status": "error",
        "message": "Endpoint not found",
        "timestamp": datetime.now().isoformat()
    }), 404


@app.errorhandler(405)
def method_not_allowed(e):
    return jsonify({
        "credit": CREDIT_INFO,
        "status": "error",
        "message": "Method not allowed. Use GET request",
        "timestamp": datetime.now().isoformat()
    }), 405


if __name__ == '__main__':
    print("=" * 50)
    print(f"🚀 API Developed by: {CREDIT_INFO['developer']}")
    print(f"📢 Main Channel: {CREDIT_INFO['main_channel']}")
    print(f"🔧 API Channel: {CREDIT_INFO['api_channel1']}")
    print("=" * 50)
    print("📌 Endpoint: /mafu-region?uid=<uid>&key=mafu")
    print("=" * 50)
    app.run(host='0.0.0.0', port=5000, debug=True)