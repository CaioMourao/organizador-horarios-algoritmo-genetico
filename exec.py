import json
from pathlib import Path

from motor import resolver


def main():
    arquivo = Path(__file__).resolve().parent / "dados" / "comp01-10.json"
    instancia = json.loads(arquivo.read_text(encoding="utf-8"))
    resultado = resolver(instancia, "genetico")
    print(len(resultado["grade"]), resultado["aptidao"])


if __name__ == "__main__":
    main()
