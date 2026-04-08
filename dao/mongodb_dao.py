import pymongo
from config.settings import MONGODB_URI, DATABASE_NAME

class MongoDBDAO:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(MongoDBDAO, cls).__new__(cls)
            cls._instance._connect()
        return cls._instance

    def _connect(self):
        self.connected = False
        if MONGODB_URI:
            try:
                self.client = pymongo.MongoClient(MONGODB_URI)
                self.db = self.client[DATABASE_NAME]
                # Hacemos un ping para verificar que la conexión es real
                self.client.admin.command('ping')
                self.connected = True
            except Exception as e:
                print(f"Error conectando a MongoDB Atlas: {e}")

    def insert_session(self, session):
        if self.connected:
            try:
                result = self.db.sessions.insert_one(session.to_dict())
                return result.inserted_id
            except Exception as e:
                print(f"Error al insertar sesión: {e}")
        return None

    def insert_volume_event(self, volume_event):
        if self.connected:
            try:
                self.db.volume_events.insert_one(volume_event.to_dict())
            except Exception as e:
                print(f"Error al insertar evento de volumen: {e}")