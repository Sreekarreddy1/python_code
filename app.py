from fastapi import FastAPI

app = FastAPI()

@app.get("/hotel")
def get_hotel():

    return {
        "hotel_name": "Grand Palace",
        "room_type": "Luxury Suite",
        "price": 12000,
        "available": True
    }
