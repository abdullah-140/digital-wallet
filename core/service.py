"""Local demonstration issuer and simulated government credit ledger."""
import base64, json, sqlite3, time, uuid, os
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric import ec, utils
from cryptography.hazmat.primitives import hashes, serialization

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.getenv('WALLET_DATA_DIR', ROOT / 'local_data'))
DATA.mkdir(parents=True, exist_ok=True)
KEY = DATA / 'issuer.pem'
if not KEY.exists():
    key = ec.generate_private_key(ec.SECP256R1())
    try:
        with KEY.open('xb') as f:
            f.write(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
        try: KEY.chmod(0o600)
        except OSError: pass
    except FileExistsError: pass
ISSUER = serialization.load_pem_private_key(KEY.read_bytes(), password=None)

def b64(b): return base64.urlsafe_b64encode(b).decode().rstrip('=')
def b64decode(s): return base64.urlsafe_b64decode(s + '=' * (-len(s)%4))
def encode(obj): return b64(json.dumps(obj, ensure_ascii=False, separators=(',', ':')).encode())
def sign(text):
    r,s = utils.decode_dss_signature(ISSUER.sign(text.encode(), ec.ECDSA(hashes.SHA256())))
    return b64(r.to_bytes(32,'big')+s.to_bytes(32,'big'))
def public_jwk():
    n=ISSUER.public_key().public_numbers()
    return {'kty':'EC','crv':'P-256','x':b64(n.x.to_bytes(32,'big')),'y':b64(n.y.to_bytes(32,'big'))}

PROFILE={'name':'سالم عبدالله','identity':'DEMO-ID-1024','birth':'1996-05-14','nationality':'سعودي (افتراضي)','identity_issued':'2020-01-01','valid_until':'2030-12-31','license':'DEMO-DL-2048','license_type':'خصوصي','license_issued':'2024-09-01','license_until':'2030-08-31','passport':'DEMO-P-3072','passport_issued':'2024-02-01','passport_until':'2034-02-01','passport_country':'السعودية (افتراضي)'}
ID_FIELDS=['name','identity','birth','nationality','identity_issued','valid_until']
LICENSE_FIELDS=['license','license_type','license_issued','license_until']
PASSPORT_FIELDS=['name','passport','birth','nationality','passport_country','passport_issued','passport_until']
POLICIES={
    'hotel':['name','identity','valid_until'],
    'hospital':['name','birth','identity'],
    'rental':['name','identity','license','license_type','license_until'],
    'traffic':ID_FIELDS+LICENSE_FIELDS,
    'civil':ID_FIELDS,
    'passport_domestic':ID_FIELDS,
    'passport_international':PASSPORT_FIELDS,
    'telecom':['name','identity','valid_until'],
    'age_check':['age_over_18'],
}
PROFILE['age_over_18']='نعم'
SERVICES={'identity':('تجديد الهوية',10000),'fine':('سداد مخالفة',15000),'license':('تجديد رخصة القيادة',20000)}

def issue(holder):
    # Validate shape and public point; never accept a private key.
    if not isinstance(holder,dict) or holder.get('kty')!='EC' or holder.get('crv')!='P-256' or 'd' in holder: raise ValueError('Invalid device public key')
    x,y=(b64decode(holder[k]) for k in ('x','y'))
    if len(x)!=32 or len(y)!=32: raise ValueError('Invalid public key')
    ec.EllipticCurvePublicNumbers(int.from_bytes(x,'big'),int.from_bytes(y,'big'),ec.SECP256R1()).public_key()
    holder={k:holder[k] for k in ('kty','crv','x','y')}
    now=int(time.time()); credentials={}
    for audience,fields in POLICIES.items():
        payload=encode({'v':1,'iss':'wallet-local-demo','aud':audience,'iat':now,'exp':now+86400,'holder':holder,'claims':{k:PROFILE[k] for k in fields}})
        credentials[audience]=payload+'.'+sign(payload)
    return {'credentials':credentials,'issuer':public_jwk(),'expires':now+86400,'profile':PROFILE}

def connect():
    db=sqlite3.connect(DATA/'wallet.sqlite3', timeout=10)
    db.row_factory=sqlite3.Row
    db.execute('CREATE TABLE IF NOT EXISTS ledger (id TEXT PRIMARY KEY, label TEXT NOT NULL, amount INTEGER NOT NULL, created INTEGER NOT NULL)')
    db.executemany('INSERT OR IGNORE INTO ledger VALUES (?,?,?,?)', [('refund-a','استرداد رسوم خدمة',50000,1700000000),('refund-b','استرداد رصيد منصة حكومية',25000,1700086400)])
    db.commit();return db

def state(db):
    return {'balance':db.execute('SELECT COALESCE(SUM(amount),0) FROM ledger').fetchone()[0], 'transactions':[dict(r) for r in db.execute('SELECT * FROM ledger ORDER BY created DESC, id DESC')], 'services':[{ 'id':k,'label':v[0],'amount':v[1]} for k,v in SERVICES.items()]}
def wallet_state():
    db=connect()
    try:return state(db)
    finally:db.close()
def pay(service, request_id):
    if service not in SERVICES or str(uuid.UUID(request_id))!=request_id:raise ValueError('Invalid payment request')
    label,amount=SERVICES[service];db=connect()
    try:
        db.execute('BEGIN IMMEDIATE'); existing=db.execute('SELECT label,amount FROM ledger WHERE id=?',(request_id,)).fetchone()
        if existing:
            if existing['label']!=label or existing['amount']!=-amount: raise ValueError('Request ID already used')
        else:
            if state(db)['balance']<amount: raise ValueError('الرصيد غير كافٍ')
            db.execute('INSERT INTO ledger VALUES (?,?,?,?)',(request_id,label,-amount,int(time.time())))
        result=state(db);db.commit();return result
    finally:db.close()
def api(path,method,body=None):
    if path=='/api/issuer/' and method=='GET':return public_jwk()
    if path=='/api/issue/' and method=='POST':return issue(body['holder'])
    if path=='/api/wallet/' and method=='GET':return wallet_state()
    if path=='/api/pay/' and method=='POST':return pay(body['service'],body['request_id'])
    raise LookupError('Endpoint not found')
