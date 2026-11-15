import time
from backend.indexer.indexer import SearchEngineIndex

def main():
    start = time.time()
    print("Initialisation du SearchEngineIndex...")
    engine = SearchEngineIndex()
    engine.load_or_build(force_rebuild=True)
    print(f"Indexation et calculs terminés en {time.time() - start:.2f} secondes !")

if __name__ == "__main__":
    main()
