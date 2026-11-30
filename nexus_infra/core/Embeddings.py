import os
from typing import List

from sentence_transformers import CrossEncoder, SentenceTransformer
from config import CROSS_ENCODER_MODEL_NAME, EMBEDDING_MODEL_NAME
import config

class EmbeddingEngine:
    def __init__(self):
        print(f"loading {EMBEDDING_MODEL_NAME} engine...")
        os.environ["HF_TOKEN"]=config.HF_TOKEN
        self.model=SentenceTransformer(EMBEDDING_MODEL_NAME,use_auth_token=config.HF_TOKEN)
        self.modelcross=CrossEncoder(CROSS_ENCODER_MODEL_NAME)
        
    def generate(self,text:str)->List[float]:
        return self.model.encode(text).tolist()
    
    def cross_encode(self,pairs):
        return self.modelcross.predict(pairs)