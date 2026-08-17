import os
from typing import List

from sentence_transformers import SentenceTransformer
from config import EMBEDDING_MODEL_NAME
import config

class EmbeddingEngine:
    def __init__(self):
        print(f"loading {EMBEDDING_MODEL_NAME} engine...")
        os.environ["HF_TOKEN"]=config.HF_TOKEN
        self.model=SentenceTransformer(EMBEDDING_MODEL_NAME,use_auth_token=config.HF_TOKEN)
        
    def generate(self,text:str)->List[float]:
        return self.model.encode(text).tolist()