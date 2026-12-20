from fastapi import APIRouter, status

from app.models.product import (
    ProductCreate,
    ProductUpdate,
    ProductResponse,
    StockUpdate,
    StockReservation
)

from app.services.product_service import (
    create_product,
    get_all_products,
    get_product_by_id,
    update_product,
    delete_product,
    update_stock,
    check_availability,
    reserve_stock,
    release_stock
)


router = APIRouter(
    prefix="/products",
    tags=["Product Management"]
)


@router.post(
    "",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED
)
async def add_product(product: ProductCreate):
    return await create_product(
        product.model_dump()
    )


@router.get("", response_model=list[ProductResponse])
async def view_products():
    return await get_all_products()


@router.get("/{product_id}", response_model=ProductResponse)
async def view_product(product_id: str):
    return await get_product_by_id(product_id)


@router.put("/{product_id}", response_model=ProductResponse)
async def edit_product(product_id: str, product: ProductUpdate):
    return await update_product(
        product_id,
        product.model_dump(exclude_unset=True)
    )


@router.delete("/{product_id}")
async def remove_product(product_id: str):
    return await delete_product(product_id)


@router.patch("/{product_id}/stock", response_model=ProductResponse)
async def change_stock(product_id: str, stock: StockUpdate):
    return await update_stock(
        product_id,
        stock.quantity_change
    )


@router.get("/{product_id}/availability")
async def product_availability(product_id: str):
    return await check_availability(product_id)


@router.post(
    "/{product_id}/stock/reserve",
    response_model=ProductResponse
)
async def reserve_product_stock(
    product_id: str,
    reservation: StockReservation
):
    return await reserve_stock(
        product_id,
        reservation.quantity
    )


@router.post(
    "/{product_id}/stock/release",
    response_model=ProductResponse
)
async def release_product_stock(
    product_id: str,
    reservation: StockReservation
):
    return await release_stock(
        product_id,
        reservation.quantity
    )