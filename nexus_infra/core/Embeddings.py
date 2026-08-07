from typing import List

from sentence_transformers import SentenceTransformer
from config import EMBEDDING_MODEL_NAME

class EmbeddingEngine:
    def __init__(self):
        print(f"loading {EMBEDDING_MODEL_NAME} engine...")
        self.model=SentenceTransformer(EMBEDDING_MODEL_NAME)
        
    def generate(self,text:str)->List[float]:
        return self.model.encode(text).tolist()