from fastapi import FastAPI

app = FastAPI()

@app.get("/")

async def root():
    return {"message": "Hello World"}



@app.get("/songs/{song_id}")
async def get_song(song_id: int):
    return {"song_id": song_id}