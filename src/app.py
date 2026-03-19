
import os
from flask import Flask, request, jsonify
from flask_migrate import Migrate
from flask_cors import CORS
from utils import APIException, generate_sitemap
from admin import setup_admin
from models import db, User, Fav_planet, Fav_char, Planets, Characters

app = Flask(__name__)
app.url_map.strict_slashes = False

db_url = os.getenv("DATABASE_URL")
if db_url is not None:
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url.replace("postgres://", "postgresql://")
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:////tmp/test.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

MIGRATE = Migrate(app, db)
db.init_app(app)
CORS(app)
setup_admin(app)

@app.errorhandler(APIException)
def handle_invalid_usage(error):
    return jsonify(error.to_dict()), error.status_code

@app.route('/')
def sitemap():
    return generate_sitemap(app)

@app.route('/people', methods=['GET'])
def get_all_people():
    people = Characters.get_all_characters()
    return jsonify([p.serialize() for p in people]), 200

@app.route('/people/<int:people_id>', methods=['GET'])
def get_one_person(people_id):
    person = Characters.get_a_char(people_id)
    if person is None:
        return jsonify({"msg": "Character not found"}), 404
    return jsonify(person.serialize()), 200

@app.route('/planets', methods=['GET'])
def get_all_planets():
    planets = Planets.get_all_planets()
    return jsonify([p.serialize() for p in planets]), 200

@app.route('/planets/<int:planet_id>', methods=['GET'])
def get_one_planet(planet_id):
    planet = Planets.get_a_planet(planet_id)
    if planet is None:
        return jsonify({"msg": "Planet not found"}), 404
    return jsonify(planet.serialize()), 200

@app.route('/users', methods=['GET'])
def get_users():
    users = User.get_all_users()
    return jsonify([u.serialize() for u in users]), 200

@app.route('/users/favorites', methods=['GET'])
def get_user_favorites():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({"msg": "Missing user_id query parameter"}), 400
    
    fav_planets = Fav_planet.get_by_user(user_id)
    fav_chars = Fav_char.get_by_user(user_id)
    
    return jsonify({
        "planets": [f.serialize() for f in fav_planets],
        "characters": [f.serialize() for f in fav_chars]
    }), 200

@app.route('/favorite/planet/<int:planet_id>', methods=['POST'])
def add_favorite_planet(planet_id):
    user_id = request.json.get("user_id")
    if not user_id: return jsonify({"msg": "user_id required"}), 400
    
    new_fav = Fav_planet(user_id=user_id, planet_id=planet_id)
    db.session.add(new_fav)
    db.session.commit()
    return jsonify({"msg": "Favorite planet added"}), 201

@app.route('/favorite/people/<int:people_id>', methods=['POST'])
def add_favorite_people(people_id):
    user_id = request.json.get("user_id")
    if not user_id: return jsonify({"msg": "user_id required"}), 400
    
    new_fav = Fav_char(user_id=user_id, char_id=people_id)
    db.session.add(new_fav)
    db.session.commit()
    return jsonify({"msg": "Favorite character added"}), 201

@app.route('/favorite/planet/<int:planet_id>', methods=['DELETE'])
def delete_favorite_planet(planet_id):
    user_id = request.json.get("user_id")
    fav = db.session.execute(db.select(Fav_planet).filter_by(user_id=user_id, planet_id=planet_id)).scalar_one_or_none()
    if fav:
        db.session.delete(fav)
        db.session.commit()
        return jsonify({"msg": "Favorite planet deleted"}), 200
    return jsonify({"msg": "Favorite not found"}), 404

@app.route('/favorite/people/<int:people_id>', methods=['DELETE'])
def delete_favorite_people(people_id):
    user_id = request.json.get("user_id")
    fav = db.session.execute(db.select(Fav_char).filter_by(user_id=user_id, char_id=people_id)).scalar_one_or_none()
    if fav:
        db.session.delete(fav)
        db.session.commit()
        return jsonify({"msg": "Favorite character deleted"}), 200
    return jsonify({"msg": "Favorite not found"}), 404

if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 3000))
    app.run(host='0.0.0.0', port=PORT, debug=False)