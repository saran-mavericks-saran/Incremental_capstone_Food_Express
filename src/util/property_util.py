from src.config import settings


class PropertyUtil:
    @staticmethod
    def get_property_string() -> str:
        server = f"{settings.host},{settings.port}" if settings.port else settings.host
        base = (
            f"DRIVER={{{settings.driver}}};"
            f"SERVER={server};"
            f"DATABASE={settings.database};"
            "TrustServerCertificate=yes;"
        )
        if settings.trusted_connection:
            return base + "Trusted_Connection=yes;"
        return base + f"UID={settings.username};PWD={settings.password};"