"""
Fake News Detection System
Main entry point for running the Flask application.
"""

from app.routes import create_app

# Create the Flask application
app = create_app()

if __name__ == "__main__":
    print("=" * 50)
    print("🔍 Fake News Detection System")
    print("=" * 50)
    print("Starting server at http://127.0.0.1:5000")
    print("API endpoint: POST /api/analyze")
    print("Health check: GET /api/health")
    print("=" * 50)
    
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
