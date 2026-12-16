from contextlib import contextmanager
from dataclasses import dataclass
from typing import Annotated, Generator

from fastapi import Depends, FastAPI, HTTPException, Query, status
from pydantic import BaseModel, Field

app = FastAPI(
    title="Dependency Injection Demo",
    description="Experiment 8: get_db() and pagination dependencies",
    version="1.0.0",
)

# =============================================================================
# SIMULATED DATABASE LAYER
# =============================================================================

@dataclass
class DatabaseSession:
    """Simulates a DB connection/session."""
    is_open: bool = False
    query_log: list[str] = None

    def __post_init__(self):
        self.query_log = []

    def open(self):
        self.is_open = True
        self.query_log.append("-- OPENED CONNECTION --")

    def close(self):
        self.is_open = False
        self.query_log.append("-- CLOSED CONNECTION --")

    def execute(self, query: str):
        if not self.is_open:
            raise RuntimeError("Session not open")
        self.query_log.append(query)
        return f"Result for: {query}"


# In-memory "database" for demo
FAKE_USERS_DB = [
    {"id": 1, "name": "Alice", "email": "alice@example.com"},
    {"id": 2, "name": "Bob", "email": "bob@example.com"},
    {"id": 3, "name": "Carol", "email": "carol@example.com"},
    {"id": 4, "name": "Dave", "email": "dave@example.com"},
    {"id": 5, "name": "Eve", "email": "eve@example.com"},
    {"id": 6, "name": "Frank", "email": "frank@example.com"},
    {"id": 7, "name": "Grace", "email": "grace@example.com"},
    {"id": 8, "name": "Heidi", "email": "heidi@example.com"},
    {"id": 9, "name": "Ivan", "email": "ivan@example.com"},
    {"id": 10, "name": "Judy", "email": "judy@example.com"},
]


# =============================================================================
# DEPENDENCY: get_db() — yield-based (setup + teardown)
# =============================================================================

def get_db() -> Generator[DatabaseSession, None, None]:
    """
    FastAPI dependency that provides a database session.

    Yield-based dependencies:
    - Code BEFORE yield = setup (runs before route)
    - Code AFTER yield = teardown (runs after route, even on exception)
    - The yielded value is injected into the route parameter
    """
    db = DatabaseSession()
    db.open()
    try:
        yield db  # Route receives this DatabaseSession instance
    finally:
        db.close()  # Always runs — cleanup guaranteed


# Type alias for cleaner route signatures
DbSession = Annotated[DatabaseSession, Depends(get_db)]


# =============================================================================
# DEPENDENCY: pagination — reusable query params
# =============================================================================

@dataclass
class PaginationParams:
    """Encapsulates pagination logic."""
    page: int = 1
    size: int = 10

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.size

    @property
    def limit(self) -> int:
        return self.size


def pagination(
    page: Annotated[int, Query(ge=1, description="Page number (1-indexed)")] = 1,
    size: Annotated[int, Query(ge=1, le=100, description="Items per page")] = 10,
) -> PaginationParams:
    """
    Dependency that extracts and validates pagination params.

    Returns a PaginationParams object with computed offset/limit.
    Multiple routes can reuse this — no duplicated Query() declarations.
    """
    return PaginationParams(page=page, size=size)


Pagination = Annotated[PaginationParams, Depends(pagination)]


# =============================================================================
# DEPENDENCY: common query params (filter + sort)
# =============================================================================

@dataclass
class FilterParams:
    """Common query filters for list endpoints."""
    search: str | None = None
    sort_by: str = "id"
    sort_order: str = "asc"

    def apply(self, items: list[dict]) -> list[dict]:
        """Apply filters and sorting to a list of dicts."""
        result = items

        if self.search:
            search_lower = self.search.lower()
            result = [
                item for item in result
                if search_lower in item["name"].lower()
                or search_lower in item["email"].lower()
            ]

        reverse = self.sort_order == "desc"
        result.sort(key=lambda x: x.get(self.sort_by, ""), reverse=reverse)

        return result


def filters(
    search: Annotated[str | None, Query(description="Search name or email")] = None,
    sort_by: Annotated[str, Query(description="Field to sort by")] = "id",
    sort_order: Annotated[str, Query(pattern="^(asc|desc)$")] = "asc",
) -> FilterParams:
    """Dependency for common filter/sort parameters."""
    return FilterParams(search=search, sort_by=sort_by, sort_order=sort_order)


Filters = Annotated[FilterParams, Depends(filters)]


# =============================================================================
# PYDANTIC MODELS
# =============================================================================

class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    email: str = Field(pattern=r"^[^@]+@[^@]+\.[^@]+$")


class UserPublic(BaseModel):
    id: int
    name: str
    email: str


class PaginatedResponse(BaseModel):
    items: list[UserPublic]
    total: int
    page: int
    size: int
    pages: int


# =============================================================================
# ROUTES
# =============================================================================

@app.get("/")
def root():
    return {"message": "Dependency Injection Demo API"}


@app.get("/health")
def health_check():
    return {"status": "ok"}


# -----------------------------------------------------------------------------
# Route using get_db() — demonstrates session lifecycle
# -----------------------------------------------------------------------------

@app.get("/users/db-info")
def db_info(db: DbSession):
    """
    Shows that the same session is shared within one request.
    The dependency runs once per request, yields the session,
    and closes it after the response.
    """
    # Simulate a query
    db.execute("SELECT version()")
    return {
        "session_open": db.is_open,
        "queries_executed": len(db.query_log),
        "query_log": db.query_log,
    }


# -----------------------------------------------------------------------------
# Route using pagination + filters — reusable query logic
# -----------------------------------------------------------------------------

@app.get("/users", response_model=PaginatedResponse)
def list_users(
    pagination: Pagination,
    filters: Filters,
    db: DbSession,  # Also uses db to show multi-dependency injection
):
    """
    Combines multiple dependencies:
    - pagination: page, size → offset, limit
    - filters: search, sort_by, sort_order → filtered/sorted list
    - db: database session (logged for demo)
    """
    db.execute("SELECT * FROM users")

    # Apply filters
    filtered = filters.apply(FAKE_USERS_DB)
    total = len(filtered)

    # Apply pagination
    paginated = filtered[pagination.offset : pagination.offset + pagination.limit]

    return PaginatedResponse(
        items=[UserPublic(**u) for u in paginated],
        total=total,
        page=pagination.page,
        size=pagination.size,
        pages=(total + pagination.size - 1) // pagination.size,
    )


# -----------------------------------------------------------------------------
# Route demonstrating dependency OVERRIDE (for testing)
# -----------------------------------------------------------------------------

# This is a "real" dependency that would hit an external service
async def get_external_api_key() -> str:
    """Simulates fetching an API key from a vault/config."""
    return "prod-secret-key-12345"


ExternalApiKey = Annotated[str, Depends(get_external_api_key)]


@app.get("/external-call")
def external_call(api_key: ExternalApiKey):
    """In production, this calls a real external API."""
    return {"message": "Called external API", "key_prefix": api_key[:8] + "..."}


# =============================================================================
# DEPENDENCY OVERRIDE DEMO (for testing)
# =============================================================================

# To test /external-call without real external calls:
# 1. Create a test override
# 2. Apply it to app.dependency_overrides
# 3. Run tests
# 4. Clear overrides

def override_get_external_api_key() -> str:
    """Test double — returns a fake key."""
    return "test-key-override"


# Uncomment to enable override for manual testing:
# app.dependency_overrides[get_external_api_key] = override_get_external_api_key


# =============================================================================
# CLASS-BASED DEPENDENCY (alternative pattern)
# =============================================================================

class PaginationClass:
    """Class-based dependency with __call__ method."""

    def __init__(
        self,
        page: Annotated[int, Query(ge=1)] = 1,
        size: Annotated[int, Query(ge=1, le=100)] = 10,
    ):
        self.page = page
        self.size = size

    def __call__(self) -> PaginationParams:
        return PaginationParams(page=self.page, size=self.size)


# Usage: PaginationClassDep = Annotated[PaginationParams, Depends(PaginationClass)]


# =============================================================================
# SUB-DEPENDENCY (dependency that depends on another dependency)
# =============================================================================

def get_current_user_id(db: DbSession) -> int:
    """
    A dependency that ITSELF depends on get_db().
    This creates a dependency chain: route → get_current_user_id → get_db
    """
    # In real app: decode JWT, look up user in DB, return user_id
    db.execute("SELECT user_id FROM sessions WHERE token = '...'")
    return 42  # Simulated authenticated user ID


CurrentUserId = Annotated[int, Depends(get_current_user_id)]


@app.get("/my-profile")
def my_profile(user_id: CurrentUserId, db: DbSession):
    """
    This route gets BOTH the user_id (from sub-dependency)
    and the db session (direct dependency).
    FastAPI resolves the entire dependency graph automatically.
    """
    db.execute(f"SELECT * FROM users WHERE id = {user_id}")
    return {"user_id": user_id, "message": "Profile data would go here"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)