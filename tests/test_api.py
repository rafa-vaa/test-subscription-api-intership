import pytest

class TestSubscriptionAPI:
    """Test suite for subscription API endpoints"""

    def test_root_endpoint(self, client):
        """Test root endpoint returns correct message"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "Subscription API is running!" in data["message"]

    def test_health_check(self, client):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"

    def test_create_subscription_success(self, client, sample_subscription):
        """Test successful subscription creation"""
        response = client.post("/subscriptions/", json=sample_subscription)
        assert response.status_code == 201
        
        data = response.json()
        assert data["email"] == sample_subscription["email"]
        assert data["name"] == sample_subscription["name"]
        assert data["plan"] == sample_subscription["plan"]
        assert data["is_active"] is True
        assert "id" in data
        assert "created_at" in data

    def test_create_subscription_invalid_email(self, client):
        """Test subscription creation with invalid email"""
        invalid_data = {
            "email": "invalid-email",  # Missing @
            "name": "Test User",
            "plan": "basic"
        }
        response = client.post("/subscriptions/", json=invalid_data)
        assert response.status_code == 422
        assert "Email must contain @ symbol" in response.text

    def test_create_subscription_empty_name(self, client):
        """Test subscription creation with empty name"""
        invalid_data = {
            "email": "test@example.com",
            "name": "",  # Empty name
            "plan": "basic"
        }
        response = client.post("/subscriptions/", json=invalid_data)
        assert response.status_code == 422

    def test_create_subscription_invalid_plan(self, client):
        """Test subscription creation with invalid plan"""
        invalid_data = {
            "email": "test@example.com",
            "name": "Test User",
            "plan": "invalid_plan"  # Not in enum
        }
        response = client.post("/subscriptions/", json=invalid_data)
        assert response.status_code == 422

    def test_create_subscription_duplicate_email(self, client, sample_subscription):
        """Test duplicate email handling"""
        # Create first subscription
        response1 = client.post("/subscriptions/", json=sample_subscription)
        assert response1.status_code == 201
        
        # Try to create with same email
        response2 = client.post("/subscriptions/", json=sample_subscription)
        assert response2.status_code == 409
        assert "already registered" in response2.json()["detail"]

    def test_get_subscriptions_empty(self, client):
        """Test getting subscriptions when none exist"""
        response = client.get("/subscriptions/")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 0

    def test_get_subscriptions_with_data(self, client, sample_subscription, sample_subscription_2):
        """Test getting subscriptions with data"""
        # Create two subscriptions
        client.post("/subscriptions/", json=sample_subscription)
        client.post("/subscriptions/", json=sample_subscription_2)
        
        response = client.get("/subscriptions/")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2

    def test_get_subscription_by_id_success(self, client, sample_subscription):
        """Test getting subscription by ID"""
        # Create subscription
        create_response = client.post("/subscriptions/", json=sample_subscription)
        subscription_id = create_response.json()["id"]
        
        # Get by ID
        response = client.get(f"/subscriptions/{subscription_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == subscription_id
        assert data["email"] == sample_subscription["email"]

    def test_get_subscription_by_id_not_found(self, client):
        """Test getting non-existent subscription"""
        response = client.get("/subscriptions/999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"]

    def test_update_subscription_success(self, client, sample_subscription):
        """Test successful subscription update"""
        # Create subscription
        create_response = client.post("/subscriptions/", json=sample_subscription)
        subscription_id = create_response.json()["id"]
        
        # Update subscription
        update_data = {"name": "Updated Name", "plan": "premium"}
        response = client.put(f"/subscriptions/{subscription_id}", json=update_data)
        assert response.status_code == 200
        
        data = response.json()
        assert data["name"] == "Updated Name"
        assert data["plan"] == "premium"
        assert data["email"] == sample_subscription["email"]  # Unchanged

    def test_update_subscription_not_found(self, client):
        """Test updating non-existent subscription"""
        update_data = {"name": "Updated Name"}
        response = client.put("/subscriptions/999", json=update_data)
        assert response.status_code == 404

    def test_update_subscription_duplicate_email(self, client, sample_subscription, sample_subscription_2):
        """Test updating subscription with duplicate email"""
        # Create two subscriptions
        response1 = client.post("/subscriptions/", json=sample_subscription)
        response2 = client.post("/subscriptions/", json=sample_subscription_2)
        
        subscription_id = response1.json()["id"]
        
        # Try to update first subscription with second's email
        update_data = {"email": sample_subscription_2["email"]}
        response = client.put(f"/subscriptions/{subscription_id}", json=update_data)
        assert response.status_code == 409

    def test_delete_subscription_success(self, client, sample_subscription):
        """Test successful subscription deletion"""
        # Create subscription
        create_response = client.post("/subscriptions/", json=sample_subscription)
        subscription_id = create_response.json()["id"]
        
        # Delete subscription
        response = client.delete(f"/subscriptions/{subscription_id}")
        assert response.status_code == 204
        
        # Verify deletion
        get_response = client.get(f"/subscriptions/{subscription_id}")
        assert get_response.status_code == 404

    def test_delete_subscription_not_found(self, client):
        """Test deleting non-existent subscription"""
        response = client.delete("/subscriptions/999")
        assert response.status_code == 404

    def test_toggle_active_success(self, client, sample_subscription):
        """Test successful active status toggle"""
        # Create subscription
        create_response = client.post("/subscriptions/", json=sample_subscription)
        subscription_id = create_response.json()["id"]
        original_status = create_response.json()["is_active"]
        
        # Toggle active status
        response = client.patch(f"/subscriptions/{subscription_id}/toggle-active")
        assert response.status_code == 200
        
        data = response.json()
        assert data["is_active"] != original_status
        
        # Toggle again
        response2 = client.patch(f"/subscriptions/{subscription_id}/toggle-active")
        assert response2.status_code == 200
        assert response2.json()["is_active"] == original_status

    def test_toggle_active_not_found(self, client):
        """Test toggling active status of non-existent subscription"""
        response = client.patch("/subscriptions/999/toggle-active")
        assert response.status_code == 404

    def test_subscription_workflow(self, client):
        """Test complete subscription workflow"""
        # Create
        subscription_data = {
            "email": "workflow@example.com",
            "name": "Workflow User",
            "plan": "basic"
        }
        create_response = client.post("/subscriptions/", json=subscription_data)
        assert create_response.status_code == 201
        subscription_id = create_response.json()["id"]
        
        # Read
        get_response = client.get(f"/subscriptions/{subscription_id}")
        assert get_response.status_code == 200
        
        # Update
        update_data = {"plan": "premium"}
        update_response = client.put(f"/subscriptions/{subscription_id}", json=update_data)
        assert update_response.status_code == 200
        assert update_response.json()["plan"] == "premium"
        
        # Toggle
        toggle_response = client.patch(f"/subscriptions/{subscription_id}/toggle-active")
        assert toggle_response.status_code == 200
        assert toggle_response.json()["is_active"] is False
        
        # Delete
        delete_response = client.delete(f"/subscriptions/{subscription_id}")
        assert delete_response.status_code == 204
