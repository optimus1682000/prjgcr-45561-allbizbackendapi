from fastapi import FastAPI
app = FastAPI()

@app.get("/")
def hello(name: str = "World"):
    """return a friendly HTTP greeting"""
    return {g
        "message": f"hello {name}!"
    }