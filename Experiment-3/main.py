from fastapi import FastAPI, HTTPException, Path, Query

app = FastAPI(
    title="Product Catalog API",
    description="Experiment 3: Path and query parameters",
    version="1.0.0",
)

items = [
    {"id": 1, "name": "Python Crash Course", "category": "books", "price": 499.0, "in_stock": True},
    {"id": 2, "name": "FastAPI Guide", "category": "books", "price": 799.0, "in_stock": True},
    {"id": 3, "name": "Mechanical Keyboard", "category": "electronics", "price": 2499.0, "in_stock": False},
    {"id": 4, "name": "USB-C Hub", "category": "electronics", "price": 1499.0, "in_stock": True},
    {"id": 5, "name": "Notebook", "category": "stationery", "price": 99.0, "in_stock": True},
]

@app.get("/")
def root():
    return {"message": "Product catalog API is running"}

# Static route must come before dynamic routes like /items/{item_id}
@app.get("/items/summary")
def items_summary():
    categories = sorted({item["category"] for item in items})
    return {
        "total_items": len(items),
        "categories": categories,
        "in_stock": sum(1 for item in items if item["in_stock"]),
    }

@app.get("/items")
def list_items(
    category: str | None = Query(
        default=None,
        description="Filter by category, for example: books or electronics",
    ),
    limit: int = Query(
        default=4,
        ge=1,
        le=100,
        description="Maximum number of items to return",
    ),
    max_price: float | None = Query(
        default=None,
        ge=0,
        description="Return items priced at or below this value",
    ),
    in_stock: bool | None = Query(
        default=None,
        description="Filter by stock availability",
    ),
):
    results = items
    if category is not None:
        results = [item for item in results if item["category"].lower() == category.lower()]
    if max_price is not None:
        results = [item for item in results if item["price"] <= max_price]
    if in_stock is not None:
        results = [item for item in results if item["in_stock"] == in_stock]
    return results[:limit]

@app.get("/items/{item_id}")
def get_item(
    item_id: int = Path(
        ...,
        gt=0,
        description="Positive integer ID of the item",
    )
):
    for item in items:
        if item["id"] == item_id:
            return item
    raise HTTPException(
        status_code=404,
        detail=f"Item with id {item_id} not found",
    )
