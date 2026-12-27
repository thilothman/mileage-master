import zipfile,struct,hashlib,datetime,sys,os
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import rsa,padding
SRC,OUT,HTML,JS=sys.argv[1:5]
KEY='/tmp/w/new-debug-key.pem'
if os.path.exists(KEY): key=serialization.load_pem_private_key(open(KEY,'rb').read(),None)
else:
    key=rsa.generate_private_key(65537,2048); open(KEY,'wb').write(key.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption()))
n=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,'Petrol Log')])
cert=(x509.CertificateBuilder().subject_name(n).issuer_name(n).public_key(key.public_key()).serial_number(x509.random_serial_number()).not_valid_before(datetime.datetime(2026,1,1)).not_valid_after(datetime.datetime(2056,1,1)).sign(key,hashes.SHA256()))
certder=cert.public_bytes(serialization.Encoding.DER)
zin=zipfile.ZipFile(SRC)
f=open(OUT,"wb");NEW={}
for i in zin.infolist():
    if i.filename.startswith('META-INF/') and i.filename.endswith(('.SF','.RSA','.MF')): continue
    data=zin.read(i.filename)
    if i.filename=='assets/index.html': data=open(HTML,'rb').read()
    if i.filename=='assets/logic.js': data=open(JS,'rb').read()
    if i.filename in ('AndroidManifest.xml','classes3.dex') and os.environ.get('PATCHED'): data=open('/tmp/w/'+i.filename,'rb').read()
    zi=zipfile.ZipInfo(i.filename,i.date_time); zi.compress_type=i.compress_type; zi.external_attr=i.external_attr; zi.create_system=i.create_system
    if zi.compress_type==0:
        al=4096 if i.filename.endswith('.so') else 4
        hdr=30+len(i.filename.encode())
        pad=(-(f.tell()+hdr))%al
        if pad:
            # extra needs >=4 bytes
            while pad<4: pad+=al
            zi.extra=struct.pack('<HH',0xD935,pad-4)+b'\0'*(pad-4)
    # write via zipfile into our file manually
    zi.header_offset=f.tell()
    import io
    zo=zipfile.ZipFile(f,'a') if False else None
    # manual write
    if zi.compress_type==8:
        import zlib
        c=zlib.compressobj(9,zlib.DEFLATED,-15); comp=c.compress(data)+c.flush()
    else: comp=data
    zi.CRC=zipfile.crc32(data); zi.compress_size=len(comp); zi.file_size=len(data)
    name=zi.filename.encode()
    f.write(struct.pack('<IHHHHHIIIHH',0x04034b50,20,0x0800 if any(ord(ch)>127 for ch in zi.filename) else 0,zi.compress_type,(zi.date_time[3]<<11)|(zi.date_time[4]<<5)|(zi.date_time[5]//2),((zi.date_time[0]-1980)<<9)|(zi.date_time[1]<<5)|zi.date_time[2],zi.CRC,zi.compress_size,zi.file_size,len(name),len(zi.extra)))
    f.write(name);f.write(zi.extra);f.write(comp)
    NEW[i.filename]=zi
cd_off=f.tell()
for i in zin.infolist():
    if i.filename not in NEW: continue
    zi=NEW[i.filename];name=zi.filename.encode()
    f.write(struct.pack('<IHHHHHHIIIHHHHHII',0x02014b50,0x0314,20,0,zi.compress_type,(zi.date_time[3]<<11)|(zi.date_time[4]<<5)|(zi.date_time[5]//2),((zi.date_time[0]-1980)<<9)|(zi.date_time[1]<<5)|zi.date_time[2],zi.CRC,zi.compress_size,zi.file_size,len(name),0,0,0,0,zi.external_attr,zi.header_offset))
    f.write(name)
cd_end=f.tell(); cnt=len(NEW)
f.close()
# sign v2
d=open(OUT,'rb').read()
sec=d[:cd_off]; cd=d[cd_off:cd_end]
eocd=struct.pack('<IHHHHIIH',0x06054b50,0,0,cnt,cnt,len(cd),cd_off,0)
def chunks(b):
    for k in range(0,len(b),1<<20): yield b[k:k+(1<<20)]
def digest():
    ds=[]
    for part in (sec,cd,eocd):
        for c in chunks(part): ds.append(hashlib.sha256(b'\xa5'+struct.pack('<I',len(c))+c).digest())
    return hashlib.sha256(b'\x5a'+struct.pack('<I',len(ds))+b''.join(ds)).digest()
dg=digest()
def lp(b): return struct.pack('<I',len(b))+b
digests=lp(struct.pack('<I',0x0103)+lp(dg))
certs=lp(lp(certder))
signed=lp(digests)+lp(certs)+lp(b'')  # additional attrs empty
signed=lp(digests)+certs+lp(b'')
pub=key.public_key().public_bytes(serialization.Encoding.DER,serialization.PublicFormat.SubjectPublicKeyInfo)
sig=key.sign(signed if False else signed[0:0]+signed[0:],padding.PKCS1v15(),hashes.SHA256()) if False else None
# signed data = lp(digests)+lp(certs_seq)+lp(attrs)
sd=lp(digests)+lp(lp(certder))+lp(b'')
sig=key.sign(sd,padding.PKCS1v15(),hashes.SHA256())
signer=lp(sd)+lp(lp(struct.pack('<I',0x0103)+lp(sig)))+lp(pub)
v2=lp(lp(signer))
pair=struct.pack('<Q',4+len(v2))+struct.pack('<I',0x7109871a)+v2
blk_size=len(pair)+8+16
block=struct.pack('<Q',blk_size)+pair+struct.pack('<Q',blk_size)+b'APK Sig Block 42'
# digest must be over the original sections (no block) - done. now assemble
newcd_off=cd_off+len(block)
eocd2=struct.pack('<IHHHHIIH',0x06054b50,0,0,cnt,cnt,len(cd),newcd_off,0)
open(OUT,'wb').write(sec+block+cd+eocd2)
print('ok',len(sec+block+cd+eocd2))
