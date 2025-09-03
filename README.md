🏀 Sports Blog Web App

A Flask-based sports blog web application where users can register, log in, post blogs, read sports news, and get personalized blog recommendations using machine learning (TF-IDF + Cosine Similarity). The app features a dark-themed UI built with Tailwind CSS and stores data in MongoDB.

🚀 Features

📰 Latest Sports News
Integrated with the NewsAPI
 to fetch top sports headlines.

🧑‍💻 User Authentication
Users can register, log in, and log out securely. Passwords are hashed using bcrypt.

✍️ Create & Read Blogs
Authenticated users can create blogs. All blogs are displayed in a clean card layout.

📈 Blog Click Tracking
Each blog view is tracked and counted. Users can see click stats.

🎯 Personalized Blog Recommendations
Based on blog titles/content the user has interacted with. Implemented using TF-IDF vectorization and cosine similarity.

💅 Modern UI (Dark Mode)
Stylish and responsive design using Tailwind CSS with glassmorphism-style card backgrounds and glowing buttons.

🧰 Tech Stack
Layer	Technology
Backend	Flask (Python)
Frontend	Tailwind CSS, Jinja2 Templates
Database	MongoDB
Auth	Flask-Login, Bcrypt
ML	Scikit-learn (TF-IDF, Cosine Similarity)
News API	NewsAPI
📂 Project Structure
.
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── register.html
│   ├── login.html
│   ├── create_blog.html
│   ├── user_blogs.html
│   ├── blog_detail.html
│   └── recommendations.html
├── static/              # (Optional for extra styling/assets)
├── app.py               # Main application
├── requirements.txt     # Python dependencies
└── README.md            # This file

⚙️ Setup Instructions

Clone the repo:

git clone https://github.com/your-username/sports-blog.git
cd sports-blog


Set up a virtual environment:

python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate


Install dependencies:

pip install -r requirements.txt


Run MongoDB locally
Make sure MongoDB is running on localhost:27017.

Set your API Key
Replace the placeholder in app.py:

newsapi = NewsApiClient(api_key='your_actual_newsapi_key')


Run the app:

python app.py


Then open your browser at:
👉 http://127.0.0.1:5000/

🔐 Environment Variables (Optional)

To keep secrets secure, you can use a .env file with python-dotenv
:

NEWSAPI_KEY=your_api_key
SECRET_KEY=your_secret

📝 Future Improvements

Add support for images in user blogs

User profile pages

Pagination for news and blogs

Comment system

Like/bookmark features

🤝 Contributing

Feel free to fork the project and open pull requests. Feedback and improvements are welcome!
