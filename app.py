from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)
app.secret_key = "secret123"

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///data.db'
app.config['UPLOAD_FOLDER'] = 'static/uploads'

db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50))
    password = db.Column(db.String(50))

class Ad(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100))
    price = db.Column(db.String(50))
    description = db.Column(db.String(300))
    image = db.Column(db.String(100))
    lat = db.Column(db.Float)
    lon = db.Column(db.Float)
    user_id = db.Column(db.Integer)

class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.String(300))
    sender = db.Column(db.Integer)
    receiver = db.Column(db.Integer)

@app.route('/')
def index():
    ads = Ad.query.all()
    return render_template('index.html', ads=ads)

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        user = User(username=request.form['username'], password=request.form['password'])
        db.session.add(user)
        db.session.commit()
        return redirect('/login')
    return render_template('register.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username'], password=request.form['password']).first()
        if user:
            session['user'] = user.id
            return redirect('/')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

@app.route('/add', methods=['GET','POST'])
def add():
    if 'user' not in session:
        return redirect('/login')

    if request.method == 'POST':
        file = request.files['image']
        filename = file.filename
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        ad = Ad(
            title=request.form['title'],
            price=request.form['price'],
            description=request.form['description'],
            lat=float(request.form['lat']),
            lon=float(request.form['lon']),
            image=filename,
            user_id=session['user']
        )

        db.session.add(ad)
        db.session.commit()
        return redirect('/')
    return render_template('add.html')

@app.route('/profile')
def profile():
    if 'user' not in session:
        return redirect('/login')
    ads = Ad.query.filter_by(user_id=session['user']).all()
    return render_template('profile.html', ads=ads)

@app.route('/delete/<int:id>')
def delete(id):
    ad = Ad.query.get(id)
    if ad and ad.user_id == session.get('user'):
        db.session.delete(ad)
        db.session.commit()
    return redirect('/profile')

@app.route('/chat/<int:user_id>', methods=['GET','POST'])
def chat(user_id):
    if request.method == 'POST':
        msg = Message(text=request.form['text'], sender=session['user'], receiver=user_id)
        db.session.add(msg)
        db.session.commit()

    messages = Message.query.filter(
        ((Message.sender==session['user']) & (Message.receiver==user_id)) |
        ((Message.sender==user_id) & (Message.receiver==session['user']))
    ).all()

    return render_template('chat.html', messages=messages)

if __name__ == '__main__':
    os.makedirs('static/uploads', exist_ok=True)
    db.create_all()
    app.run(debug=True)
