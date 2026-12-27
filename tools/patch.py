import struct,zlib,hashlib,zipfile
src='/downloads/PetrolLog-0.7.apk'
z=zipfile.ZipFile(src)
m=z.read('AndroidManifest.xml')
t,hs,sz,n,ns,fl,ss,st=struct.unpack('<HHIIIIII',m[8:36]); assert ns==0 and not fl&0x100 and t==1
poolsize=sz
offs=struct.unpack('<%dI'%n,m[36:36+4*n]); base=8+ss
S=[]
for o in offs:
    p=base+o; l=struct.unpack('<H',m[p:p+2])[0]; assert l<0x8000
    S.append(m[p+2:p+2+2*l].decode('utf-16le'))
OLD='app.petrolmileage'
for i,s in enumerate(S):
    if s=='app.petrolmileage': S[i]='app.petrolmilage2'
    elif s=='app.petrolmileage.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION': S[i]='app.petrolmilage2.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION'
    elif s=='app.petrolmileage.fp': S[i]='app.petrolmileage.fq'
    elif s=='app.petrolmileage.mlkitinitprovider': S[i]='app.petrolmilage2.mlkitinitprovider'
    elif s=='Petrol Log': S[i]='Petrol Log 2'
    elif s=='0.7': S[i]='0.9'
assert 'app.petrolmileage.MainActivity' in S
data=b'';no=[]
for s in S:
    no.append(len(data)); b=s.encode('utf-16le'); data+=struct.pack('<H',len(s))+b+b'\0\0'
while len(data)%4: data+=b'\0'
newss=28+4*n
pool=struct.pack('<HHIIIIII',1,28,newss+len(data),n,0,0,newss,0)+struct.pack('<%dI'%n,*no)+data
rest=m[8+poolsize:]
out=struct.pack('<HHI',3,8,8+len(pool)+len(rest))+pool+rest
open('AndroidManifest.xml','wb').write(out)
# dex
d=bytearray(z.read('classes3.dex'))
needle=b'\x14app.petrolmileage.fp\x00'
assert d.count(needle)==1
k=d.find(needle); d[k+1+19]=ord('q')
open('/tmp/w/chk.txt','w').write(str(d[k:k+22]))
d[8:12]=struct.pack('<I',zlib.adler32(bytes(d[12:]))&0xffffffff) if False else d[8:12]
d[12:32]=hashlib.sha1(bytes(d[32:])).digest()
d[8:12]=struct.pack('<I',zlib.adler32(bytes(d[12:]))&0xffffffff)
open('classes3.dex','wb').write(bytes(d))
print(S[28 if False else S.index('Petrol Log 2')], 'ok')
