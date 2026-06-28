import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from graphrag_nexus.core.config import settings
from graphrag_nexus.core.database import init_db
from graphrag_nexus.knowledge_graph.neo4j_client import neo4j_client
from graphrag_nexus.api.routes import router as api_router
from graphrag_nexus.api.websocket import router as ws_router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting up GraphRAG Nexus...")
    await init_db()
    await neo4j_client.connect()
    
    yield
    
    # Shutdown
    logger.info("Shutting down GraphRAG Nexus...")
    await neo4j_client.close()

app = FastAPI(
    title=settings.APP_NAME,
    lifespan=lifespan
)

# CORS config
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")
app.include_router(ws_router, prefix="/ws")

@app.get("/health")
async def health_check():
    neo4j_alive = await neo4j_client.check_connection()
    return {
        "status": "healthy" if neo4j_alive else "degraded",
        "neo4j": "connected" if neo4j_alive else "disconnected"
    }
