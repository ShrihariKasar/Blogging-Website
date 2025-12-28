from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
import os
from werkzeug.utils import secure_filename
from werkzeug.security import check_password_hash
from datetime import datetime

app = Flask(__name__)
app.secret_key = '35471fefc0534d0e747e7f4d2994d5543fba8fc1cd3164e8934ff3e788b4a287'

UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# MySQL Connection
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root2",
    database="avni_blog"
)
cursor = db.cursor(dictionary=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def home():
    try:
        cursor.execute("SELECT * FROM blogs ORDER BY created_at DESC")
        blogs = cursor.fetchall()

        cursor.execute("SELECT DISTINCT category FROM blogs")
        categories = [row['category'] for row in cursor.fetchall()]
        categorized_blogs = {cat: [b for b in blogs if b['category'].strip().lower() == cat.strip().lower()] for cat in categories}

        return render_template('index.html', blogs=blogs, categorized_blogs=categorized_blogs)
    except Exception as e:
        print("Homepage Error:", e)
        flash("Something went wrong while loading blogs.", "danger")
        return render_template('index.html', blogs=[], categorized_blogs={})

@app.route('/add_blog', methods=["GET", "POST"])
def add_blog():
    if 'user' not in session:
        flash("Please log in to add a blog", "warning")
        return redirect(url_for('login'))

    if request.method == "POST":
        blog_id = request.form.get('blog_id')
        title = request.form['title']
        content = request.form['content']
        category = request.form['category']
        tag = request.form['tag']
        image = request.files.get('image')
        filename = None

        if image and allowed_file(image.filename):
            filename = secure_filename(image.filename)
            image.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        if blog_id:
            if filename:
                cursor.execute(
                    "UPDATE blogs SET title=%s, content=%s, image_filename=%s, category=%s, tag=%s WHERE id=%s",
                    (title, content, filename, category, tag, blog_id)
                )
            else:
                cursor.execute(
                    "UPDATE blogs SET title=%s, content=%s, category=%s, tag=%s WHERE id=%s",
                    (title, content, category, tag, blog_id)
                )
            flash("Blog updated successfully!", "success")
        else:
            created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            cursor.execute(
                "INSERT INTO blogs (title, content, image_filename, category, tag, created_at) VALUES (%s, %s, %s, %s, %s, %s)",
                (title, content, filename, category, tag, created_at)
            )
            flash("Blog added successfully!", "success")

        db.commit()
        return redirect(url_for('home'))

    return render_template('add_blog.html', is_edit=False)

@app.route('/edit/<int:id>')
def edit_blog(id):
    if 'user' not in session:
        flash("Unauthorized access", "danger")
        return redirect(url_for('login'))

    cursor.execute("SELECT * FROM blogs WHERE id = %s", (id,))
    blog = cursor.fetchone()

    if not blog:
        flash("Blog not found", "danger")
        return redirect(url_for('home'))

    return render_template('add_blog.html', blog=blog, is_edit=True)

@app.route('/delete/<int:id>')
def delete_blog(id):
    if 'user' in session:
        cursor.execute("DELETE FROM blogs WHERE id = %s", (id,))
        db.commit()
        flash("Blog deleted successfully!", "success")
    else:
        flash("Unauthorized action", "danger")
    return redirect(url_for('home'))

def get_blogs_by_category(category_name):
    cursor.execute("SELECT * FROM blogs WHERE LOWER(category) = %s ORDER BY created_at DESC", (category_name.lower(),))
    return cursor.fetchall()

@app.route('/shopping')
def shopping():
    cursor.execute("SELECT * FROM blogs WHERE category = 'shopping'")
    blogs = cursor.fetchall()
    return render_template("shopping.html", blogs=blogs)

@app.route('/travel')
def travel():
    cursor.execute("SELECT * FROM blogs WHERE category = 'travel'")
    blogs = cursor.fetchall()
    return render_template("travel.html", blogs=blogs)

@app.route('/beauty')
def beauty():
    cursor.execute("SELECT * FROM blogs WHERE category = 'beauty'")
    blogs = cursor.fetchall()
    return render_template("beauty.html", blogs=blogs)

@app.route('/home')
def home_blogs():
    cursor.execute("SELECT * FROM blogs WHERE category = 'home'")
    blogs = cursor.fetchall()
    return render_template("home.html", blogs=blogs)

@app.route('/login', methods=["GET", "POST"])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()

        if user and check_password_hash(user['password'], password):
            session['user'] = email
            flash("Login successful", "success")
            return redirect(url_for('home'))
        else:
            flash("Invalid email or password", "danger")

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    flash("Logged out successfully", "info")
    return redirect(url_for('home'))

if __name__ == '__main__':
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)
    app.run(debug=True)