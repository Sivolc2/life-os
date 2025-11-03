from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os
from contextlib import asynccontextmanager

# Load environment variables from .env file if it exists
# This is particularly useful for local development.
# In production, environment variables should be set through the deployment environment.

# Determine the directory of the current file (main.py)
current_dir = os.path.dirname(os.path.abspath(__file__))

# Construct the path to the .env file relative to main.py
env_path_backend = os.path.join(current_dir, '.env')

# Construct the path to the .env file in the project root (if applicable)
project_root_env = os.path.join(current_dir, '..', '..', '.env') # Assuming repo_src/backend/main.py

if os.path.exists(env_path_backend):
    print(f"Loading environment variables from: {env_path_backend}")
    load_dotenv(dotenv_path=env_path_backend)
elif os.path.exists(project_root_env) and os.path.basename(os.getcwd()) != "backend":
    # Only load project root .env if not already in backend (where local .env takes precedence)
    print(f"Loading environment variables from project root: {project_root_env}")
    load_dotenv(dotenv_path=project_root_env)
else:
    print("No .env file found in backend directory or project root, or backend/.env takes precedence. Relying on system environment variables.")

# Import database setup function AFTER loading env vars,
# as db connection might depend on them.
from repo_src.backend.database.setup import init_db
from repo_src.backend.database import models, connection # For example endpoints
from repo_src.backend.functions.items import router as items_router # Import the items router
from repo_src.backend.functions.social_graph import router as social_graph_router # Import the comprehensive social graph router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize database
    print("Application startup: Initializing database...")
    init_db() # Initialize database and create tables

    # Auto-load state from file if it exists and database is empty
    from repo_src.backend.services.state_manager import get_state_manager
    from repo_src.backend.database.connection import get_db

    state_manager = get_state_manager()
    if state_manager.state_exists():
        print(f"State file found at: {state_manager.get_state_file_path()}")

        # Check if database is empty
        db = next(get_db())
        try:
            person_count = db.query(models.Person).count()

            if person_count == 0:
                print("Database is empty. Auto-loading state from file...")
                stats = state_manager.import_state(db, clear_existing=False)
                print(f"State auto-loaded: {stats}")
            else:
                print(f"Database already contains {person_count} people. Skipping auto-load.")
        finally:
            db.close()
    else:
        print("No state file found. Starting with empty database.")

    print("Application startup complete.")
    yield
    # Shutdown: Clean up resources if needed
    print("Application shutdown: Cleaning up resources...")
    # Any cleanup code would go here
    print("Application shutdown complete.")

app = FastAPI(title="LifeOS Social Graph API", version="1.0.0", lifespan=lifespan)

# Configure CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Frontend origin
    allow_credentials=True,
    allow_methods=["*"],  # Allow all methods
    allow_headers=["*"],  # Allow all headers
)

# Include all routers
app.include_router(items_router)
app.include_router(social_graph_router)

@app.get("/")
async def read_root():
    """A simple root endpoint to confirm the API is running."""
    return {"message": "Welcome to the Backend API. Database is initialized."}

@app.get("/api/hello")
async def read_hello():
    """A simple API endpoint to test connectivity."""
    return {"message": "Hello from FastAPI Backend!"}

# Example (commented out) CRUD endpoints would go here
# You would typically put these in separate router files (e.g., in an `api` or `routers` directory)
# and include them in the main app.

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "8000")), log_level=os.getenv("LOG_LEVEL", "info").lower())
