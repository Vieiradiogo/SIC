from pathlib import Path
import secrets
with Path('.env').open('x') as out:
    out.write('POSTGRES_USER=campus\nPOSTGRES_DB=notifications\nPORT=8080\n')
    for key in ['JWT_SECRET','POSTGRES_PASSWORD']:
        out.write(key+'='+secrets.token_hex(32)+'\n')
Path('.env').chmod(0o600)
