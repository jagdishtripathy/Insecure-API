from flask import Flask, request, jsonify, send_file, Response
import os
import subprocess
import sqlite3
import jwt

app = Flask(__name__)

# Secret key for JWT
SECRET_KEY = "super_insecure_secret_key"

# Dummy data
users = [
    {"id": 1, "name": "Jagadish", "email": "jagadish@hacker.com"},
    {"id": 2, "name": "CyberGuy", "email": "cyber@myAPI.com"},
    {"id": 3, "name": "Alice Smith", "email": "alice@myAPI.com"},
    {"id": 4, "name": "Bob Johnson", "email": "bob@myAPI.com"},
    {"id": 5, "name": "Charlie Brown", "email": "charlie@myAPI.com"},
    {"id": 6, "name": "Diana Prince", "email": "diana@myAPI.com"},
    {"id": 7, "name": "Ethan Hunt", "email": "ethan@myAPI.com"},
    {"id": 8, "name": "Fiona Gallagher", "email": "fiona@myAPI.com"},
    {"id": 9, "name": "George Wilson", "email": "george@myAPI.com"},
    {"id": 10, "name": "Hannah Montana", "email": "hannah@myAPI.com"},
    {"id": 11, "name": "Ian Malcolm", "email": "ian@myAPI.com"},
    {"id": 12, "name": "Julia Roberts", "email": "julia@myAPI.com"}
]

# Home route
@app.route('/')
def home():
    return "API is running!"

# GET all users
@app.route('/users', methods=['GET'])
def get_users():
    return jsonify(users), 200

# GET user by ID
@app.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    user = next((u for u in users if u['id'] == user_id), None)
    return jsonify(user) if user else ("User not found", 404)

# POST create new user
@app.route('/users', methods=['POST'])
def create_user():
    data = request.json
    if not data.get('name') or not data.get('email'):
        return " Name and Email required", 400
    new_user = {
        "id": users[-1]['id'] + 1,
        "name": data['name'],
        "email": data['email']
    }
    users.append(new_user)
    return jsonify(new_user), 201

# PUT update user
@app.route('/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    data = request.json
    user = next((u for u in users if u['id'] == user_id), None)
    if not user:
        return " User not found", 404
    user['name'] = data.get('name', user['name'])
    user['email'] = data.get('email', user['email'])
    return jsonify(user), 200

# DELETE user
@app.route('/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    global users
    users = [u for u in users if u['id'] != user_id]
    return "🗑️ User deleted successfully", 200

# Search users by name (case-insensitive) - Vulnerable to XSS
@app.route('/search', methods=['GET'])
def search_users():
    name_query = request.args.get('name', '')
    result = [u for u in users if name_query.lower() in u['name'].lower()]
    # Vulnerable to XSS - directly returning user input without sanitization
    if not result:
        return Response(f"<p>No results found for: {name_query}</p>", mimetype='text/html')
    return jsonify(result), 200

# Command Injection vulnerability
@app.route('/ping', methods=['GET'])
def ping_host():
    host = request.args.get('host', 'localhost')
    # Vulnerable to command injection
    try:
        # Using Windows-compatible ping command
        output = subprocess.check_output(f"ping -n 1 {host}", shell=True)
        return output.decode('utf-8')
    except Exception as e:
        return f"Error pinging host: {str(e)}", 500

# IDOR/Path Traversal vulnerability
@app.route('/user_data/<path:filename>', methods=['GET'])
def get_user_data(filename):
    # Define the directory where files are stored
    base_directory = os.path.join(os.getcwd(), "user_data")  # Adjust this path as needed

    # Construct the full file path
    file_path = os.path.join(base_directory, filename)

    # Check if the file exists and serve it
    try:
        return send_file(file_path)
    except FileNotFoundError:
        return "File not found", 404

# Weak Authentication
@app.route('/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    # Hardcoded credentials - weak authentication
    if username == 'admin' and password == 'password123':
        # Generate JWT token
        token = jwt.encode({'username': username, 'role': 'admin'}, SECRET_KEY, algorithm='HS256')
        return jsonify({'token': token}), 200
    return "Invalid credentials", 401

# Broken Access Control
@app.route('/admin', methods=['GET'])
def admin_panel():
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return "Unauthorized", 401
    
    token = auth_header.split(' ')[1]
    try:
        # No proper verification of JWT claims
        payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        # No check for admin role
        return jsonify({'message': 'Welcome to admin panel', 'sensitive_data': 'Super secret information'}), 200
    except:
        return "Invalid token", 401

# SQL Injection vulnerability - modified GET user by ID
@app.route('/users/sql/<user_id>', methods=['GET'])
def get_user_sql(user_id):
    # Create an in-memory SQLite database with user data
    conn = sqlite3.connect(':memory:')
    c = conn.cursor()
    c.execute('CREATE TABLE users (id INTEGER, name TEXT, email TEXT)')
    for user in users:
        c.execute('INSERT INTO users VALUES (?, ?, ?)', (user['id'], user['name'], user['email']))
    conn.commit()
    
    # Vulnerable to SQL injection
    query = f"SELECT * FROM users WHERE id = {user_id}"
    try:
        # This is intentionally vulnerable to SQL injection
        # In a real application, you would use parameterized queries like:
        # c.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        c.execute(query)
        result = c.fetchall()  # Fetch all matching rows
        conn.close()
        if result:
            return jsonify([{'id': row[0], 'name': row[1], 'email': row[2]} for row in result]), 200
        return "User not found", 404
    except sqlite3.Warning as w:
        # Handle the "You can only execute one statement at a time" warning
        conn.close()
        return f"SQL Warning: Multiple statements detected. SQLite can only execute one statement at a time.", 400
    except sqlite3.Error as e:
        conn.close()
        return f"SQL Error: {str(e)}", 500

if __name__ == '__main__':
    app.run(debug=True, threaded=True, host="0.0.0.0", port=5000)
