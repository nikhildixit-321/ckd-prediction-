import os
import warnings
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from src.pipeline.predict_pipeline import PredictPipeline

warnings.filterwarnings("ignore")

app = FastAPI(title="CKD Prediction ML API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

pipeline = PredictPipeline()


class PatientData(BaseModel):
    model_key: str = "rf"
    age: float = 48.0
    bp: float = 80.0
    sg: float = 1.020
    al: float = 0.0
    su: float = 0.0
    bgr: float = 121.0
    bu: float = 36.0
    sc: float = 1.2
    sod: float = 135.0
    pot: float = 4.5
    hemo: float = 15.4
    pcv: float = 44.0
    wc: float = 7800.0
    rc: float = 5.2
    rbc: str = "normal"
    pc: str = "normal"
    pcc: str = "notpresent"
    ba: str = "notpresent"


@app.get("/")
def health_check():
    return {"status": "ok", "models": list(pipeline.models.keys())}


@app.post("/predict")
def predict(data: PatientData):
    input_dict = data.model_dump()
    model_key = input_dict.pop("model_key", "rf")
    try:
        return pipeline.predict(input_dict, model_key)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/predict-all")
def predict_all(data: PatientData):
    input_dict = data.model_dump()
    input_dict.pop("model_key", None)
    try:
        return pipeline.predict_all(input_dict)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=int(os.getenv("PORT", 8000)), reload=True)
