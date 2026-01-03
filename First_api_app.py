from flask import Flask, request, jsonify
from functools import wraps
import jwt
import datetime
from werkzeug.security import check_password_hash

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-super-secret-key-change-in-production'

# Mock user database (in production, use real database)
USERS_DB = {
    "john": {
        "password": "password123",  # password123
        "role": "admin"
    },
    "jane": {
        "password": "password123",  # password123
        "role": "user"
    }
}

# JWT Token generation
def generate_token(username):
    payload = {
        'username': username,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
    }
    return jwt.encode(payload, app.config['SECRET_KEY'], algorithm='HS256')

# JWT Authentication decorator
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        # Get token from Authorization header
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(" ")[1]
            except:
                return jsonify({'message': 'Invalid token format'}), 401
        
        if not token:
            return jsonify({'message': 'Token is missing!'}), 401
        
        try:
            # Decode token
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            current_user = data['username']
        except jwt.ExpiredSignatureError:
            return jsonify({'message': 'Token has expired!'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'message': 'Token is invalid!'}), 401
        
        return f(current_user, *args, **kwargs)
    return decorated

# Role-based authorization decorator
def role_required(role):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            token = None
            if 'Authorization' in request.headers:
                auth_header = request.headers['Authorization']
                try:
                    token = auth_header.split(" ")[1]
                except:
                    return jsonify({'message': 'Invalid token format'}), 401
            
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            username = data['username']
            
            if USERS_DB[username]['role'] != role:
                return jsonify({'message': f'Admin access required!'}), 403
            
            return f(*args, **kwargs)
        return decorated
    return decorator

# 1. LOGIN endpoint - Get JWT token
@app.route('/api/login', methods=['POST'])
def login():
    # Debug: Print raw request data
    print("Raw data:", request.data)
    print("Content-Type:", request.headers.get('Content-Type'))
    
    # Check if JSON data is present
    if not request.is_json:
        return jsonify({'error': 'Request must be JSON'}), 400
    
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No JSON data received'}), 400
    
    username = data.get('username')
    password = data.get('password')
    
    print(f"Parsed - username: {username}, password: {password}")
    
    # Simple plain text check (for demo)
    if (username in USERS_DB and 
        USERS_DB[username]['password'] == password):
        token = generate_token(username)
        return jsonify({
            'message': 'Login successful',
            'token': token,
            'user': username,
            'role': USERS_DB[username]['role']
        }), 200
    else:
        return jsonify({'message': 'Invalid username or password'}), 401


# 2. PUBLIC endpoint - No auth required
@app.route('/api/public', methods=['GET'])
def public_endpoint():
    return jsonify({
        'message': 'This is public data accessible to everyone!',
        'data': ['item1', 'item2', 'item3']
    }), 200

# 3. PROTECTED endpoint - Token required
@app.route('/api/protected', methods=['GET'])
@token_required
def protected_endpoint(current_user):
    return jsonify({
        'message': f'Hello {current_user}! This is protected data.',
        'data': ['secret1', 'secret2', 'secret3']
    }), 200

# 4. ADMIN ONLY endpoint - Admin role required
@app.route('/api/admin', methods=['GET'])
@token_required
@role_required('admin')
def admin_endpoint(current_user):
    return jsonify({
        'message': f'Hello Admin {current_user}! Super secret admin data.',
        'data': ['admin-secret1', 'admin-secret2']
    }), 200

# Health check
@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy'}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

