from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from newsapi import NewsApiClient
from pymongo import MongoClient
from datetime import datetime
from bson import ObjectId
import bcrypt
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from flask_login import current_user

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'

# Initialize NewsAPI
newsapi = NewsApiClient(api_key='1d03df42009c420d9e9d7e58856bf212')

# MongoDB setup
client = MongoClient('mongodb://localhost:27017/')
db = client['sports_blog']
users_collection = db['users']
blogs_collection = db['blogs']
clicks_collection = db['clicks']

# Login manager setup
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

class User(UserMixin):
    def __init__(self, user_data):
        self.id = str(user_data['_id'])
        self.username = user_data['username']
        self.email = user_data['email']

@login_manager.user_loader
def load_user(user_id):
    user_data = users_collection.find_one({'_id': ObjectId(user_id)})
    return User(user_data) if user_data else None

@app.route('/')
def home():
    sports_news = newsapi.get_top_headlines(category='sports', language='en')
    return render_template('index.html', articles=sports_news['articles'])

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username'].strip()
        email = request.form['email'].strip().lower()
        password = request.form['password']
        
        # Case-insensitive email check
        existing_user = users_collection.find_one({"email": {"$regex": f"^{email}$", "$options": "i"}})
        
        if existing_user:
            flash('Email already exists')
            return redirect(url_for('register'))
        
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        users_collection.insert_one({
            'username': username,
            'email': email,
            'password': hashed_password
        })
        flash('Registration successful')
        return redirect(url_for('login'))
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email'].strip().lower()
        password = request.form['password']
        
        user_data = users_collection.find_one({"email": {"$regex": f"^{email}$", "$options": "i"}})
        if user_data and bcrypt.checkpw(password.encode('utf-8'), user_data['password']):
            user = User(user_data)
            login_user(user)
            return redirect(url_for('home'))
        flash('Invalid email or password')
    return render_template('login.html')

@app.context_processor
def inject_user():
    return dict(current_user=current_user)


@app.route('/create_blog', methods=['GET', 'POST'])
@login_required
def create_blog():
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        blogs_collection.insert_one({
            'title': title,
            'content': content,
            'author_id': ObjectId(current_user.id),
            'author_name': current_user.username,
            'created_at': datetime.now(),
            'clicks': 0
        })
        flash('Blog created successfully')
        return redirect(url_for('user_blogs'))
    return render_template('create_blog.html')

@app.route('/user_blogs')
def user_blogs():
    blogs = blogs_collection.find().sort('created_at', -1)
    return render_template('user_blogs.html', blogs=blogs)

@app.route('/blog/<blog_id>')
def view_blog(blog_id):
    blog = blogs_collection.find_one({'_id': ObjectId(blog_id)})
    if blog:
        blogs_collection.update_one(
            {'_id': ObjectId(blog_id)},
            {'$inc': {'clicks': 1}}
        )
        if current_user.is_authenticated:
            clicks_collection.insert_one({
                'user_id': ObjectId(current_user.id),
                'blog_id': ObjectId(blog_id),
                'timestamp': datetime.now()
            })
    return render_template('blog_detail.html', blog=blog)

@app.route('/recommendations')
@login_required
def recommendations():
    user_clicks = clicks_collection.find({'user_id': ObjectId(current_user.id)})
    clicked_blogs = list(blogs_collection.find({
        '_id': {'$in': [click['blog_id'] for click in user_clicks]}
    }))
    
    if not clicked_blogs:
        recommended_blogs = blogs_collection.find().limit(5)
        return render_template('recommendations.html', blogs=recommended_blogs)
    
    # Create TF-IDF matrix
    vectorizer = TfidfVectorizer(stop_words='english')
    all_blogs = list(blogs_collection.find())
    tfidf_matrix = vectorizer.fit_transform([blog['content'] for blog in all_blogs])
    
    # Calculate similarity
    cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)
    
    # Get recommendations
    recommended_blogs = []
    for clicked_blog in clicked_blogs:
        blog_idx = next(i for i, blog in enumerate(all_blogs) if blog['_id'] == clicked_blog['_id'])
        similar_scores = list(enumerate(cosine_sim[blog_idx]))
        similar_scores = sorted(similar_scores, key=lambda x: x[1], reverse=True)[1:4]
        recommended_blogs.extend([all_blogs[score[0]] for score in similar_scores])
    
    return render_template('recommendations.html', blogs=recommended_blogs)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)
    
    
@app.route('/recommendations')
@login_required
def recommendations():
    # Fetch the user's clicked blogs
    user_clicks = clicks_collection.find({'user_id': ObjectId(current_user.id)})
    clicked_blogs = list(blogs_collection.find({
        '_id': {'$in': [click['blog_id'] for click in user_clicks]}
    }))
    
    if not clicked_blogs:
        # If no clicks, show first 5 blogs
        recommended_blogs = blogs_collection.find().limit(5)
        return render_template('recommendations.html', blogs=recommended_blogs)
    
    # Extract titles of all blogs and clicked blogs
    all_blogs = list(blogs_collection.find())
    clicked_titles = [blog['title'] for blog in clicked_blogs]
    all_titles = [blog['title'] for blog in all_blogs]
    
    # Create TF-IDF matrix only on titles
    vectorizer = TfidfVectorizer(stop_words='english')
    tfidf_matrix = vectorizer.fit_transform(all_titles)
    
    # Calculate cosine similarity between clicked blog titles and all blog titles
    cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)
    
    # Get recommendations based on title similarity
    recommended_blogs = []
    for clicked_blog in clicked_blogs:
        blog_idx = next(i for i, blog in enumerate(all_blogs) if blog['_id'] == clicked_blog['_id'])
        similar_scores = list(enumerate(cosine_sim[blog_idx]))
        similar_scores = sorted(similar_scores, key=lambda x: x[1], reverse=True)[1:4]
        recommended_blogs.extend([all_blogs[score[0]] for score in similar_scores])
    
    # Remove duplicates from the recommendations
    recommended_blogs = list({blog['_id']: blog for blog in recommended_blogs}.values())

    return render_template('recommendations.html', blogs=recommended_blogs)
