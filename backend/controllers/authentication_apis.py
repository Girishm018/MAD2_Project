from flask_restful import Resource
from flask import request, jsonify, make_response
from flask_security.utils import verify_password, hash_password
from flask_security import login_user, logout_user, auth_token_required

from controllers.user_datastore import user_datastore
from controllers.database import db


# ===============================
# REGISTER API
# ===============================
import uuid

class RegisterAPI(Resource):
    def post(self):
        data = request.get_json()

        if not data:
            return make_response(jsonify({
                "message": "Missing registration data"
            }), 400)

        email = data.get("email")
        password = data.get("password")
        full_name = data.get("full_name")
        phone = data.get("phone")

        if not email or not password:
            return make_response(jsonify({
                "message": "Email and password are required"
            }), 400)

        if user_datastore.find_user(email=email):
            return make_response(jsonify({
                "message": "User already exists"
            }), 400)

        # Create Patient role
        patient_role = user_datastore.find_role("patient")
        if not patient_role:
            patient_role = user_datastore.create_role(
                name="patient",
                description="Patient Role"
            )

        user_datastore.create_user(
            email=email,
            password=hash_password(password),
            full_name=full_name,
            phone=phone,
            fs_uniquifier=str(uuid.uuid4()),
            roles=[patient_role],
        )

        db.session.commit()

        return make_response(jsonify({
            "message": "Registration successful"
        }), 201)

# ===============================
# LOGIN API
# ===============================
class LoginAPI(Resource):
    def post(self):
        data = request.get_json()

        if not data:
            return make_response(jsonify({
                "message": "Missing login credentials"
            }), 400)

        email = data.get("email")
        password = data.get("password")

        if not email or not password:
            return make_response(jsonify({
                "message": "Email and password are required"
            }), 400)

        user = user_datastore.find_user(email=email)

        if not user:
            return make_response(jsonify({
                "message": "User not found"
            }), 404)
        if user.blacklisted:
            return make_response(jsonify({
                "message": "Your account has been blacklisted"
            }), 403)
        if not verify_password(password, user.password):
            return make_response(jsonify({
                "message": "Invalid password"
            }), 401)

        login_user(user)

        auth_token = user.get_auth_token()

        return make_response(jsonify({
            "message": "Login successful",
            "user_details": {
                "email": user.email,
                "full_name": user.full_name,
                "phone": user.phone,
                "roles": [role.name for role in user.roles],
                "auth_token": auth_token
            }
        }), 200)


# ===============================
# LOGOUT API
# ===============================
class LogoutAPI(Resource):

    @auth_token_required
    def post(self):
        logout_user()
        return make_response(jsonify({
            "message": "Logout successful"
        }), 200)