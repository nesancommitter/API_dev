
How to Test First_api_app.py (curl commands)

#Run the application with below command
python First_api_app.py

# 1. LOGIN and get token
curl -X POST http://192.168.0.105:5000/api/login -H "Content-Type: application/json" -d "{\"username\":\"john\",\"password\":\"password123\"}"

# Copy the TOKEN from response

# 2. PUBLIC endpoint (no token needed)
curl http://192.168.0.105:5000/api/public

# 3. PROTECTED endpoint (token required)
curl http://192.168.0.105:5000/api/protected  -H "Authorization: Bearer YOUR_TOKEN_HERE"

# 4. ADMIN endpoint (admin token required)
curl http://192.168.0.105:5000/api/admin -H "Authorization: Bearer YOUR_ADMIN_TOKEN_HERE"
