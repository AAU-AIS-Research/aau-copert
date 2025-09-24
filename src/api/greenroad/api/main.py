import uvicorn
from fastapi import APIRouter, FastAPI
from fastapi.responses import RedirectResponse
from greenroad.api.routers import road_map, tier1, tier2, tier3
from importlib import metadata


app = FastAPI(
    title="GreenRoad",
    version=metadata.version("greenroad-api"),
    swagger_ui_parameters={"displayRequestDuration": True}
)

api_router = APIRouter(prefix="/api")
api_router.include_router(road_map.router, tags=["Map"])
api_router.include_router(tier1.router, tags=["Tier 1"])
api_router.include_router(tier2.router, tags=["Tier 2"])
api_router.include_router(tier3.router, tags=["Tier 3"])
app.include_router(api_router)

@app.get("/", include_in_schema=False)
def redirect() -> RedirectResponse:
    return RedirectResponse(url='/docs')

if __name__ == "__main__":
    uvicorn.run("greenroad.api.main:app", host="0.0.0.0", port=9220)
