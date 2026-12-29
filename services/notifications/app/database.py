import os
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
secret = Path('/run/secrets/DATABASE_URL')
url = secret.read_text().strip() if secret.exists() else os.environ.get('DATABASE_URL')
if not url:
    raise RuntimeError('Defina DATABASE_URL. Consulte o README.')
# SQLite é usado apenas nos testes locais; Docker Compose utiliza PostgreSQL.
engine = create_engine(url, pool_pre_ping=True,
                       connect_args={'check_same_thread': False} if url.startswith('sqlite') else {})
Session = sessionmaker(bind=engine, expire_on_commit=False)
Base = declarative_base()
def session():
    with Session() as db:
        yield db
