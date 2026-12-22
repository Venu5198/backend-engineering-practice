"""Product catalog, search, analytics, and inventory reservation endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query, Request, Response, status

from app.config import Settings, get_settings
from app.schemas.product import (
    CategorySummary,
    ProductCreate,
    ProductListResponse,
    ProductResponse,
    ProductUpdate,
    StockAdjustRequest,
)
from app.services.product_service import ProductService
from shared.errors import RateLimitError
from shared.redis_helpers import check_rate_limit

router = APIRouter(prefix="/api/v1/products", tags=["products"])


async def _rate_limited_service(
    request: Request,
    settings: Settings = Depends(get_settings),
) -> ProductService:
    redis = getattr(request.app.state, "redis", None)
    client_ip = request.client.host if request.client else "unknown"
    allowed, _ = await check_rate_limit(
        redis,
        bucket=f"product-api:{client_ip}",
        limit=settings.api_rate_limit,
        window_seconds=settings.api_rate_window_seconds,
    )
    if not allowed:
        raise RateLimitError("Product API rate limit exceeded.")
    return ProductService(
        collection=request.app.state.products_collection,
        redis=redis,
        settings=settings,
    )


@router.post("", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def create_product(
    payload: ProductCreate,
    service: ProductService = Depends(_rate_limited_service),
) -> ProductResponse:
    product = await service.create_product(payload.model_dump())
    return ProductResponse.model_validate(product)


@router.get("/analytics/categories", response_model=list[CategorySummary])
async def get_category_summary(
    service: ProductService = Depends(_rate_limited_service),
) -> list[CategorySummary]:
    rows = await service.category_summary()
    return [CategorySummary.model_validate(row) for row in rows]


@router.get("", response_model=ProductListResponse)
async def list_products(
    category: str | None = Query(default=None),
    search: str | None = Query(default=None),
    min_price: float | None = Query(default=None, ge=0),
    max_price: float | None = Query(default=None, ge=0),
    sort_by: str = Query(default="created_at"),
    sort_order: str = Query(default="desc", pattern="^(asc|desc)$"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    service: ProductService = Depends(_rate_limited_service),
) -> ProductListResponse:
    items, total = await service.list_products(
        category=category,
        search=search,
        min_price=min_price,
        max_price=max_price,
        sort_by=sort_by,
        sort_order=sort_order,
        page=page,
        page_size=page_size,
    )
    return ProductListResponse(
        items=[ProductResponse.model_validate(i) for i in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{sku}", response_model=ProductResponse)
async def get_product(
    sku: str,
    response: Response,
    service: ProductService = Depends(_rate_limited_service),
) -> ProductResponse:
    product, cache_status = await service.get_product(sku)
    response.headers["X-Cache"] = cache_status
    return ProductResponse.model_validate(product)


@router.patch("/{sku}", response_model=ProductResponse)
async def update_product(
    sku: str,
    payload: ProductUpdate,
    service: ProductService = Depends(_rate_limited_service),
) -> ProductResponse:
    product = await service.update_product(sku, payload.model_dump(exclude_unset=True))
    return ProductResponse.model_validate(product)


@router.delete("/{sku}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(
    sku: str,
    service: ProductService = Depends(_rate_limited_service),
) -> None:
    await service.delete_product(sku)


@router.post("/{sku}/reserve", response_model=ProductResponse)
async def reserve_stock(
    sku: str,
    payload: StockAdjustRequest,
    service: ProductService = Depends(_rate_limited_service),
) -> ProductResponse:
    product = await service.reserve_stock(sku, payload.quantity)
    return ProductResponse.model_validate(product)


@router.post("/{sku}/restore", response_model=ProductResponse)
async def restore_stock(
    sku: str,
    payload: StockAdjustRequest,
    service: ProductService = Depends(_rate_limited_service),
) -> ProductResponse:
    product = await service.restore_stock(sku, payload.quantity)
    return ProductResponse.model_validate(product)
