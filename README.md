# Technical Challenge Solution – Python Junior Backend Developer

Thank you for the opportunity to work on this challenge! This document outlines my approach to building a subscription management REST API with FastAPI.

My approach essentially tries to implement a layered design, separating concerns, ensuring data validation and database persistence while satisfying the CRUD functionalities defined for the challenge.

## Project Structure 

```
├── main.py                 # FastAPI app entry point
├── src/
│   ├── models.py           # Pydantic data models
│   ├── database.py         # SQLAlchemy models & repository
│   ├── service.py          # Business logic layer
│   └── routers.py          # API route definitions
├── tests/
│   ├── conftest.py         # Test configuration & fixtures
│   ├── test_api.py         # API endpoint tests
│   └── test_service.py     # Service layer tests
├── requirements.txt        # Python dependencies
└── README.md              
```


## Key Decisions & Assumptions

### **Technology Choices**
- **FastAPI**: Chosen for modern async support, automatic docs, and excellent developer experience
- **SQLAlchemy 2.0**: ORM with async support and modern syntax
- **Pydantic**: Strong data validation
- **SQLite**: Simple, serverless database 
- **pytest**: Comprehensive testing framework with excellent fixture support

### **Business Logic Decisions**
- **Email Uniqueness**: Enforced at service layer with proper error handling
- **Plan Validation**: Enum-based validation for `basic`, `premium`
- **Soft Defaults**: New subscriptions default to `active=True`
- **Auto-timestamps**: Automatic `created_at` and `updated_at` tracking
- **Cascading Updates**: Proper timestamp updates on modifications

### **Architecture Patterns**
- **Repository Pattern**: Clean data access abstraction. Using a uniform interface since my service layer doesn't need to know my db provider, allows to swap without changing business logic (See **database.py**, **SubscriptionRepository** class). 

- **Dependency Injection**: Testable and loosely coupled components (See **routers.py**, subscription service gets dependencies injected from outside, making components independent and easily testable)

- **Service Layer**: Centralized business logic separate from HTTP concerns

- **Response Models**: Consistent API responses with proper serialization, so that I have a consistent format

What I try to achieve by this design is to cleanly separate concerns:

HTTP Request → Router → Service → Repository → Database
                ↓         ↓          ↓
            Validation  Business   Data Access
            Response    Logic      Abstraction
            Models

 - so that changes across layers don't break others, resulting in maintainable and scalable code.


## Challenges & Solutions

### **Architecture Complexity vs. Simplicity**
**Problem**: Balancing clean architecture with challenge simplicity
**Solution**: Started with minimal working version, then iteratively improved structure to avoid falling into a perfect architecture design loophole.


## Test Coverage

### **API Tests**
-  Root and health endpoints
-  Create subscription (success and validation errors)
-  List subscriptions (empty and populated)
-  Get subscription by ID (success and not found)
-  Update subscription (success, not found, duplicate email)
-  Delete subscription (success and not found)
-  Toggle active status (success and not found)
-  Complete workflow integration test

### **Service Tests**
-  Business logic validation
-  Email uniqueness enforcement
-  Data retrieval and manipulation
-  Error handling scenarios

## 🏁 Running the Project

### **Prerequisites**
- Python 3.8+ (tested with Python 3.11.5)
- pip package manager

### **1. Clone and Setup**
```bash
git clone <repository-url>
cd test-subscription-api-intership
```

### **2. Create Virtual Environment**
```bash
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
```

### **3. Install Dependencies**
```bash
pip install -r requirements.txt
```

### **4. Run the Application**
```bash
uvicorn main:app --reload
```

The API will be available at:
- **API**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **OpenAPI Schema**: http://localhost:8000/openapi.json

### **5. Run Tests**
```bash
pytest tests/ -v
```


## Extra future enhancements

I believe that in order to launch a Restful API in a production-ready environment you will need other essential implementations that I did not deem neccessary for this challenge or that exceed the estimated time to complete this challenge.

1. Build and deploy a docker container to ensure no compatibility/dependencies issues + Make for automated setup.
2. OAuth implementation for secure authentication and authorization.
3. Integrate caching, typically using Redis library, to improve API response time.
4. Configure simple logging using logging library for proper monitoring.
