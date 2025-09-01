from flask import request, Flask, jsonify
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity, create_refresh_token
from flask_bcrypt import Bcrypt

print("All fungerar som det ska!")
app = Flask(__name__)
app.config['JWT_SECRET_KEY'] = 'super-secret-key'  # Change this to a random secret key
jwt = JWTManager(app)
bcrypt = Bcrypt(app)

#Fake database
bloggposts = {
    1: {"id": 1, "title": "Min första bloggpost", "content": "Detta är innehållet i min första bloggpost."},
    2: {"id": 2, "title": "En annan dag, enn bloggpost", "content": "Här är lite mer innehåll för min andra bloggpost."},
    3: {"id": 3, "title": "Flask och JWT", "content": "Att skydda API:er med JWT är viktigt."}
}

#Fake users
hashed_passwords_PussyDestroyer321 = bcrypt.generate_password_hash("1234").decode('utf-8')
hashed_passwords_LOLURMOM = bcrypt.generate_password_hash("password").decode('utf-8')

print(hashed_passwords_PussyDestroyer321)
print(hashed_passwords_LOLURMOM)

users = {
    "PussyDestroyer321": {"password": hashed_passwords_PussyDestroyer321, "email": "pussy.destroyer@example.com"},
    "LOLURMOM": {"password": hashed_passwords_LOLURMOM, "email": "lol.urmom@example.com"}
}

#Test för att kolla om det funkar
@app.route('/Hello', methods=['GET'])
def hello_world():
    return jsonify(message="Hello, World!")

#För att registrera en ny användare
@app.route('/register', methods=['POST'])
def register():
    username = request.json.get('username', None)
    password = request.json.get('password', None)
    email = request.json.get('email', None)

    if not username or not password or not email:
        return jsonify({"message": "Username and password are required"}), 400
    
    if username in users:
        return jsonify({"message": "User already exists"}), 400
    
    hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
    users[username] = {"password": hashed_password, "email": email}
    return jsonify({
        "message": "User registered successfully,log in to get accestoken"}), 201
#För att logga in en användare
@app.route('/login', methods=['POST'])
def login():
    username = request.json.get('username')
    password = request.json.get('password')
    user = users.get(username, None)

    if  user and bcrypt.check_password_hash(user["password"], password):
        access_token = create_access_token(identity=username)
        refresh_token = create_refresh_token(identity=username)
        return jsonify(access_token=access_token, refresh_token=refresh_token)
    else:
        return jsonify({"message": "Invalid credentials"}), 401

#För att skapa en ny accestoken
@app.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    current_user = get_jwt_identity()
    access_token = create_access_token(identity=current_user)
    return jsonify(access_token=access_token)


#Skapa blogginlägg kräver inloggning
@app.route('/blogposts', methods=['POST'])
@jwt_required()
def create_blogpost():
    title = request.json.get('title')
    content = request.json.get('content')

    if not title or not content:
        return jsonify({"message": "Title and content are required"}), 400
    
    new_id = max(bloggposts.keys()) + 1 if bloggposts else 1
    new_post = {"id": new_id, "title": title, "content": content}
    bloggposts[new_id] = new_post

    current_user = get_jwt_identity()
    print(f"Blog post created by: {current_user}")
    return jsonify(new_post), 201

    
#Hämta alla blogginlägg
@app.route('/blogposts', methods=['GET'])
def get_blogposts():
    return jsonify(list(bloggposts.values()))
#Hämta ett specifikt blogginlägg
@app.route('/blogposts/<int:post_id>', methods=['GET'])
def get_blogpost(post_id):
    post = bloggposts.get(post_id)
    if post:
        return jsonify(post)
    else:
        return jsonify({"error": "Blog post not found"}), 404
    
#Uppdatera ett blogginlägg
@app.route('/blogposts/<int:post_id>',methods=['PUT'])
@jwt_required()
def update_blogpost(post_id):
    post = bloggposts.get(post_id)
    if not post:
        return jsonify({"error": "Blog post not found"}), 404
    updated_data = request.get_json(silent=True)
    if "title" in updated_data:
        post["title"] = updated_data["title"]
        if "content" in updated_data:
            post["content"] = updated_data["content"]
    bloggposts[post_id] = post
    return jsonify(post)

#Ta bort ett blogginlägg
@app.route('/blogposts/<int:post_id>', methods=['DELETE'])
@jwt_required()
def delete_blogpost(post_id):
    if post_id in bloggposts:
        del bloggposts[post_id]
        return jsonify({"messages": "Post was deleted"})
    else:
        return jsonify({"error": "Blog post not found"}), 404

#Lägg till kommentarer till ett blogginlägg
@app.route('/blogposts/<int:post_id>/comments', methods=['POST'])
@jwt_required()
def add_comment(post_id):
    post = bloggposts.get(post_id)
    if not post:
        return jsonify({"error": "Blog post not found"}), 404
    comment = request.json.get('comment')
    if not comment:
        return jsonify({"message": "Comment is required"}), 400
    if "comments" not in post:
        post["comments"] = []
    post["comments"].append(comment)
    return jsonify(post), 201

#Hämta alla kommentarer för ett specifikt blogginlägg
@app.route('/blogposts/<int:post_id>/comments', methods=['GET'])
def get_comments(post_id):
    post = bloggposts.get(post_id)
    if not post:
        return jsonify({"error": "Blog post not found"}), 404
    comments = post.get("comments", [])
    return jsonify(comments)

if __name__ == '__main__':
    app.run(debug=True)