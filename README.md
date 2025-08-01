# Vulnerable API

This is an intentionally vulnerable API created using flask for security testing purposes with tools like Postman and Burp Suite. **DO NOT USE IN PRODUCTION!**

## Vulnerabilities Implemented

1. **SQL Injection** - `/users/sql/<user_id>` endpoint
2. **Cross-Site Scripting (XSS)** - `/search?name=<payload>` endpoint
3. **Command Injection** - `/ping?host=<payload>` endpoint
4. **Insecure Direct Object Reference (IDOR)** - `/user_data/<filename>` endpoint
5. **Weak Authentication** - `/login` endpoint with hardcoded credentials
6. **Broken Access Control** - `/admin` endpoint with no proper JWT verification
7. **No Input Validation** - `/users` POST endpoint

## Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py
```

## Testing Credentials

- Username: `admin`
- Password: `password123`

## Endpoints

- `GET /` - Home route
- `GET /users` - Get all users
- `GET /users/<user_id>` - Get user by ID (SQL Injection)
- `POST /users` - Create new user (No validation)
- `PUT /users/<user_id>` - Update user
- `DELETE /users/<user_id>` - Delete user
- `GET /search?name=<query>` - Search users by name (XSS)
- `GET /ping?host=<host>` - Ping a host (Command Injection)
- `GET /user_data/<filename>` - Get user data file (IDOR/Path Traversal)
- `POST /login` - Login with credentials (Weak Authentication)
- `GET /admin` - Admin panel (Broken Access Control)

## How to Test/Exploit These Vulnerabilities

1. **SQL Injection**
   - Test with: `http://127.0.0.1:5000/users/sql/1 OR 1=1` to retrieve all users
   - Try: `http://127.0.0.1:5000/users/sql/1' --` to bypass conditions
   - Use: `http://127.0.0.1:5000/users/sql/1 UNION SELECT 1,2,3` to test for UNION attacks
   - Note: SQLite can only execute one statement at a time, so multi-statement attacks won't work
   - In Burp Suite: Capture request and use Intruder with SQL injection payloads

2. **Cross-Site Scripting (XSS)**
   - Test with: `http://127.0.0.1:5000/search?name=<script>alert('XSS')</script>`
   - Try: `http://127.0.0.1:5000/search?name=<img src="x" onerror="alert('XSS')">`
   - Use Burp Suite to encode payloads and bypass simple filters
   - Test DOM-based XSS by manipulating URL fragments

3. **Command Injection**
   - Test with: `http://127.0.0.1:5000/ping?host=localhost & dir` (Windows) or `http://127.0.0.1:5000/ping?host=localhost; ls -la` (Linux)
   - Try: `http://127.0.0.1:5000/ping?host=localhost || whoami`
   - Use semicolons, pipes, ampersands to chain commands: `localhost; echo vulnerable`
   - In Burp Suite: Use Repeater to test different command injection payloads

4. **Insecure Direct Object Reference (IDOR)**
   - Test with: `/user_data/../../etc/passwd` (Linux) or `/user_data/../../Windows/win.ini` (Windows)
   - Try accessing other users' data by changing IDs: `/user_data/user1.txt` to `/user_data/user2.txt`
   - Use Burp Suite Intruder to enumerate files and directories
   - Test with relative paths: `http://127.0.0.1:5000/user_data/../app.py` to access source code
   - Note: All path traversal attempts must start with the `/user_data/` endpoint

5. **Weak Authentication**
   - Test default credentials at `http://127.0.0.1:5000/login`: username `admin` and password `password123`
   - Try common passwords and brute force attacks
   - Use Burp Suite Intruder for password spraying
   - Analyze JWT tokens for weaknesses using tools like JWT Debugger

6. **Broken Access Control**
   - Get a valid JWT token via `http://127.0.0.1:5000/login`
   - Decode the JWT token (use jwt.io)
   - Modify the payload to change `role` to `admin` without changing the signature
   - Send the modified token to `http://127.0.0.1:5000/admin` endpoint
   - Test for JWT signature verification bypass

7. **No Input Validation**
   - Test with malformed JSON in POST requests to endpoints like `http://127.0.0.1:5000/users`
   - Try injecting HTML/JavaScript in name or email fields
   - Send extremely large payloads to test for buffer overflows
   - Use special characters and Unicode to bypass simple validation

## Security Warning

This application is intentionally vulnerable for educational purposes. Never deploy this in a production environment or expose it to the internet.