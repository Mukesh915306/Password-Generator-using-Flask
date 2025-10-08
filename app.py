from flask import Flask, render_template, request, jsonify
import random
import string
import re

app = Flask(__name__)

def generate_password(length, use_upper, use_lower, use_digits, use_symbols):
    """Generate a password based on user specifications."""
    chars = ''
    if use_upper:
        chars += string.ascii_uppercase
    if use_lower:
        chars += string.ascii_lowercase
    if use_digits:
        chars += string.digits
    if use_symbols:
        chars += string.punctuation
    
    if not chars:
        return "Error: At least one character type must be selected."
    
    password = ''.join(random.choice(chars) for _ in range(length))
    return password

def check_password_strength(password):
    """Check password strength based on length, variety, and patterns."""
    length_score = min(len(password) // 4, 4) if len(password) >= 8 else 0
    has_upper = bool(re.search(r'[A-Z]', password))
    has_lower = bool(re.search(r'[a-z]', password))
    has_digit = bool(re.search(r'\d', password))
    has_symbol = bool(re.search(r'[!@#$%^&*(),.?":{}|<>]', password))
    variety_score = sum([has_upper, has_lower, has_digit, has_symbol])
    
    # Check for common patterns (simple entropy check)
    has_pattern = bool(re.search(r'(.)\1{2,}', password) or re.search(r'123|abc|qwe', password.lower()))
    pattern_penalty = -1 if has_pattern else 0
    
    strength_score = length_score + variety_score + pattern_penalty
    if strength_score >= 7:
        return "Strong"
    elif strength_score >= 4:
        return "Medium"
    else:
        return "Weak"

@app.route('/', methods=['GET', 'POST'])
def index():
    password = None
    strength = None
    error = None
    
    if request.method == 'POST':
        try:
            length = int(request.form['length'])
            if length < 4 or length > 50:
                error = "Length must be between 4 and 50 characters."
            else:
                use_upper = 'uppercase' in request.form
                use_lower = 'lowercase' in request.form
                use_digits = 'digits' in request.form
                use_symbols = 'symbols' in request.form
                
                password = generate_password(length, use_upper, use_lower, use_digits, use_symbols)
                if password.startswith("Error:"):
                    error = password
                else:
                    strength = check_password_strength(password)
        except ValueError:
            error = "Invalid length provided."
    
    return render_template('index.html', password=password, strength=strength, error=error)

if __name__ == '__main__':
    app.run(debug=True)
