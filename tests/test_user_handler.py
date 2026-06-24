import json
import tornado.testing
from app import make_app
from src.models.users import User
from src.config.database_config import get_db_session

class TestUserHandler(tornado.testing.AsyncHTTPTestCase):
    def get_app(self):
        return make_app()

    def setUp(self):
        super().setUp()
        # Clean the user table before each test
        with get_db_session() as db:
            db.query(User).delete()
            db.commit()

    def test_post_create_user_success(self):
        payload = {
            "name": "Bob Smith",
            "email": "bob@example.com",
            "age": 30
        }
        response = self.fetch(
            "/users",
            method="POST",
            body=json.dumps(payload),
            headers={"Content-Type": "application/json"}
        )
        assert response.code == 200
        
        data = json.loads(response.body)
        assert data["status"] == 200
        assert data["message"] == "OK"
        assert data["data"]["name"] == "Bob Smith"
        assert data["data"]["email"] == "bob@example.com"
        assert data["data"]["age"] == 30
        assert "id" in data["data"]

    def test_post_create_user_invalid_data(self):
        # Missing email and age too old
        payload = {
            "name": "B",
            "age": 150
        }
        response = self.fetch(
            "/users",
            method="POST",
            body=json.dumps(payload),
            headers={"Content-Type": "application/json"}
        )
        assert response.code == 400
        data = json.loads(response.body)
        assert data["status"] == 400
        assert "validation error" in data["message"].lower()

    def test_get_user_not_found(self):
        response = self.fetch("/users/999", method="GET")
        # Currently, get() calls service.get_user_by_id which doesn't exist yet, so we expect a 500 error!
        # Let's verify that this indeed triggers a 500 error (or similar) due to AttributeError before we fix it.
        assert response.code == 500
        data = json.loads(response.body)
        assert data["status"] == 500
        assert "get_user_by_id" in data["message"]
