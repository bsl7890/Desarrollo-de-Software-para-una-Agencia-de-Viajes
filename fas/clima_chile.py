import requests


CODIGOS_CHILE = {
    "SCFA": "Antofagasta",
    "SCAR": "Arica",
    "SCBA": "Balmaceda",
    "SCCF": "Calama",
    "SCAT": "Caldera",
    "SCCH": "Chillán",
    "SCIE": "Concepción",
    "SCCY": "Coyhaique",
    "SCIC": "Curicó",
    "SCFT": "Futaleufú",
    "SCDA": "Iquique",
    "SCIP": "Isla de Pascua",
    "SCSE": "La Serena/Coquimbo",
    "SCMK": "Melinka",
    "SCJO": "Osorno",
    "SCTE": "Puerto Montt",
    "SCCI": "Punta Arenas",
    "SCON": "Quellón",
    "SCSN": "San Antonio/Cartagena",
    "SCQN": "Santiago Centro",
    "SCEL": "Santiago Poniente",
    "SCQP": "Temuco",
    "SCVD": "Valdivia",
    "SCVM": "Viña del Mar/Valparaíso",
    "SCIR": "Juan Fernández",
    "SCRM": "Antártica",
    "SCGZ": "Puerto Williams",
    "SCFM": "Porvenir",
    "SCRG": "Rancagua",
    "SCGE": "Los Ángeles",
    "SCTN": "Chaitén",
    "SCCC": "Chile Chico",
    "SCHR": "Cochrane",
    "SCNT": "Puerto Natales",
}


class ClimaChileService:
    BASE_URL = "https://api.boostr.cl/weather/{codigo}.json"

    @classmethod
    def obtener_codigos(cls):
        return dict(CODIGOS_CHILE)

    @classmethod
    def obtener_clima(cls, codigo: str):
        codigo_limpio = codigo.strip()
        if codigo_limpio not in CODIGOS_CHILE:
            return None

        url = cls.BASE_URL.format(codigo=codigo_limpio)
        headers = {"accept": "application/json"}

        try:
            response = requests.get(url, headers=headers, timeout=5)
            response.raise_for_status()
            payload = response.json()
            data = payload.get("data", payload)

            return {
                "codigo": codigo_limpio,
                "lugar": CODIGOS_CHILE[codigo_limpio],
                "ciudad_pais": f"{CODIGOS_CHILE[codigo_limpio]}, Chile",
                "estado": data.get("status") or data.get("condition") or "Sin dato",
                "temperatura": data.get("temp") or data.get("temperature") or "N/D",
                "humedad": data.get("humidity") or "N/D",
            }
        except requests.RequestException as e:
            print(f"⚠ No se pudo consultar el clima en Boostr ({codigo_limpio}): {e}")
            return {
                "codigo": codigo_limpio,
                "lugar": CODIGOS_CHILE[codigo_limpio],
                "ciudad_pais": f"{CODIGOS_CHILE[codigo_limpio]}, Chile",
                "estado": "No disponible sin conexión",
                "temperatura": "N/D",
                "humedad": "N/D",
            }