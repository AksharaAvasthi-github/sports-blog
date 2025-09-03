from pymongo import MongoClient

# Connect to your MongoDB
client = MongoClient('mongodb://localhost:27017/')
db = client['sports_blog']
users_collection = db['users']

# Fetch and print emails
with open('emails_list.txt', 'w') as f:
    for user in users_collection.find({}, {"email": 1, "_id": 0}):
        email = user.get('email', '')
        print(f"Stored email: '{email}'")
        f.write(f"{email}\n")

print("Emails saved to emails_list.txt")
