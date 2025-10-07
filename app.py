from flask import Flask, request, redirect, jsonify, render_template
from flask_sqlalchemy import SQLAlchemy
import shortuuid
import os

app = Flask(__name__)

# Configure the database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///urls.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Define the URL model
class URL(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    long_url = db.Column(db.String(500), nullable=False)
    short_code = db.Column(db.String(10), unique=True, nullable=False)

    def __repr__(self):
        return f'<URL {self.short_code}>'

# Create the database tables
with app.app_context():
    db.create_all()

# API endpoint to shorten a URL
@app.route('/shorten', methods=['POST'])
def shorten_url():
    data = request.get_json()
    long_url = data.get('url')

    if not long_url:
        return jsonify({"error": "URL not provided"}), 400

    # Generate a unique short code
    short_code = shortuuid.ShortUUID().random(length=7)

    # Check if the generated short code already exists (unlikely but good practice)
    while URL.query.filter_by(short_code=short_code).first():
        short_code = shortuuid.ShortUUID().random(length=7)

    new_url = URL(long_url=long_url, short_code=short_code)
    db.session.add(new_url)
    db.session.commit()

    return jsonify({
        "short_url": f"{request.host_url}{short_code}"
    }), 201

# Redirect route
@app.route('/<short_code>')
def redirect_to_long_url(short_code):
    url_mapping = URL.query.filter_by(short_code=short_code).first()

    if url_mapping:
        return redirect(url_mapping.long_url)
    else:
        return jsonify({"error": "Short URL not found"}), 404

# Basic frontend (Optional)
@app.route('/')
def index():
    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True)