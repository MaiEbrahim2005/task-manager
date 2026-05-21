from flask import Blueprint, render_template, redirect, url_for, request, flash, session
from app.models import db, User

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/')
def index():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    return redirect(url_for('tasks.dashboard'))


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('tasks.dashboard'))

    if request.method == 'POST':
        name     = request.form.get('name', '').strip()        
        email    = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm  = request.form.get('confirm_password', '')

        if not all([name, email, password, confirm]):
            flash('All fields are required.', 'error')
            return render_template('register.html')

        if password != confirm:
            flash('Passwords do not match.', 'error')
            return render_template('register.html')

        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'error')
            return render_template('register.html')

        if User.query.filter_by(email=email).first():          
            flash('Email already registered.', 'error')
            return render_template('register.html')

        user = User(name=name, email=email)                    
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        flash('Account created! Please log in.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('tasks.dashboard'))

    if request.method == 'POST':
        # 💡 التعديل هنا: يقرأ الحقل سواء اسمه email أو identifier عشان ميعلقش
        email    = request.form.get('email', '').strip().lower() or request.form.get('identifier', '').strip().lower()
        password = request.form.get('password', '')

        user = User.query.filter_by(email=email).first()       

        if user and user.check_password(password):
            session.permanent  = True
            session['user_id'] = user.user_id                  
            session['name']    = user.name                     
            flash(f'Welcome back, {user.name}!', 'success')
            return redirect(url_for('tasks.dashboard'))

        flash('Invalid email or password.', 'error')

    return render_template('login.html')


@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))