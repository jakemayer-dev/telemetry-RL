from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

from app.api.routes.telemetry import router as telemetry_router

app = FastAPI(title="Telemetry API")

# Angular dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Total-Count"],  # lets the browser read the pagination total
)

app.include_router(telemetry_router)


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse("/docs")
