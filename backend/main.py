from db.config import Settings
from db.data_fetch import DatabaseInspector
from api import start_server
from db.query import Query

def main() -> None:
    env_settings = Settings()
    data_fetcher = DatabaseInspector(env_settings.db)
    queries = Query(data_fetcher)
    start_server(env_settings.server, queries)
    


if __name__ == "__main__":
    main()