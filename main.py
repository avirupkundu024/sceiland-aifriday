
import os
import random
from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename

# --- App Initialization ---
app = Flask(__name__, template_folder='src', static_folder='static')
app.config['SECRET_KEY'] = 'supersecretkey'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///db.sqlite'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'uploads'

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# Create upload folder if it doesn't exist
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

# --- Database Models ---
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))
    role = db.Column(db.String(20))

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- API Routes for Dashboard ---
@app.route('/api/charts')
@login_required
def chart_data():
    chart1_data = {'title': 'Quantum Flux', 'data': [random.randint(10, 100) for _ in range(10)]}
    chart2_data = {'title': 'Subspace Resonance', 'data': [random.randint(50, 200) for _ in range(10)]}
    chart3_data = {'title': 'Neutrino Surge', 'data': [random.randint(0, 50) for _ in range(10)]}
    chart4_data = {'title': 'Dark Matter Density', 'data': [random.uniform(0.1, 1.5) for _ in range(10)]}
    return jsonify({'chart1': chart1_data, 'chart2': chart2_data, 'chart3': chart3_data, 'chart4': chart4_data})

@app.route('/api/metrics')
@login_required
def metrics_data():
    metrics = {
        'power': f'{round(random.uniform(1.1, 1.5), 2)} GW',
        'shields': f'{round(random.uniform(95.0, 99.9), 1)}%',
        'life_support': random.choice(['Optimal', 'Warning', 'Critical']),
        'warp_temp': f'{round(random.uniform(300.0, 350.0), 1)} K'
    }
    return jsonify(metrics)

# --- Routes ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username')
    password = request.form.get('password')
    role = request.form.get('role')
    user = User.query.filter_by(username=username).first()
    if not user or user.password != password:
        return redirect(url_for('index'))
    login_user(user)
    if user.role == 'admin':
        return redirect(url_for('admin'))
    elif user.role == 'user':
        return redirect(url_for('user_page'))
    else:
        return redirect(url_for('guest'))

@app.route('/chat', methods=['POST'])
def chat_endpoint():
    message = request.form.get('message', '').lower()
    file = request.files.get('file')
    file_content = ''

    if file and file.filename != '':
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                file_content = f.read()
            # Here, you can process the file_content
            # For example, you could pass it to an AI model, summarize it, etc.
        except Exception as e:
            file_content = f"Error reading file: {e}"

    # Simple keyword-based responses
    if file_content:
        response_text = f"I have received your file '{file.filename}'. It contains: \n\n"
        response_text += file_content[:200] + ("..." if len(file_content) > 200 else "") # Show first 200 chars
        if message:
             response_text += f"\n\nAnd you also said: '{message}'"
    elif "hello" in message:
        response_text = "Hi there! How can I help you today?"
    elif "help" in message:
        response_text = "I'm a friendly AI assistant. You can ask me anything or upload a file for analysis."
    else:
        response_text = "That's interesting! Tell me more."

    return jsonify({"response": response_text})

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/user')
@login_required
def user_page():
    if current_user.role != 'user':
        return redirect(url_for('index'))
    return render_template('user.html')

@app.route('/admin')
@login_required
def admin():
    if current_user.role != 'admin':
        return redirect(url_for('index'))
    return render_template('admin.html')

@app.route('/guest')
@login_required
def guest():
    if current_user.role != 'guest':
        return redirect(url_for('index'))
    return render_template('guest.html')

@app.route('/profile')
@login_required
def profile():
    if current_user.role not in ['user', 'admin']:
        return redirect(url_for('index'))
    return render_template('profile.html')

@app.route('/settings')
@login_required
def settings():
    if current_user.role not in ['user', 'admin']:
        return redirect(url_for('index'))
    return render_template('settings.html')

@app.route('/analytics')
@login_required
def analytics():
    if current_user.role not in ['user', 'admin']:
        return redirect(url_for('index'))
    return render_template('analytics.html')

def create_database():
    with app.app_context():
        db.create_all()
        if not User.query.filter_by(username='admin').first():
            db.session.add(User(username='admin', password='admin', role='admin'))
        if not User.query.filter_by(username='user').first():
            db.session.add(User(username='user', password='user', role='user'))
        if not User.query.filter_by(username='guest').first():
            db.session.add(User(username='guest', password='guest', role='guest'))
        db.session.commit()

if __name__ == "__main__":
    create_database()
    app.run(debug=True)
