from contextlib import asynccontextmanager

from fastapi import FastAPI

@asynccontextmanager
async def lifespan(the_app: FastAPI):
    print("startup things")
    # Log Something, initialize any connections, dynamic settings, sanity checks, spawn metrics
    yield
    # logging, finalize metrics, email devops
    print("shutdown things")
app = FastAPI(lifespan=lifespan)

def main():
    import uvicorn
    uvicorn.run(app, port=8000, log_level="info", timeout_graceful_shutdown=3)

if __name__ =="__main__":
    main()