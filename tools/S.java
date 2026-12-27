import com.android.apksig.*;import java.io.File;import java.nio.file.*;import java.security.*;import java.security.cert.*;import java.security.spec.*;import java.util.*;import java.io.*;
public class S{public static void main(String[] a)throws Exception{
// a: in out key.der certsource.apk
PrivateKey k=KeyFactory.getInstance("RSA").generatePrivate(new PKCS8EncodedKeySpec(Files.readAllBytes(Paths.get(a[2]))));
ApkVerifier.Result r=new ApkVerifier.Builder(new File(a[3])).build().verify();
X509Certificate c=r.getSignerCertificates().get(0);
ApkSigner.SignerConfig sc=new ApkSigner.SignerConfig.Builder("petrol",k,Arrays.asList(c)).build();
new ApkSigner.Builder(Arrays.asList(sc)).setInputApk(new File(a[0])).setOutputApk(new File(a[1])).setMinSdkVersion(24).setV1SigningEnabled(true).setV2SigningEnabled(true).setV3SigningEnabled(true).build().sign();
try(OutputStream o=new FileOutputStream("cert.der")){o.write(c.getEncoded());}
System.out.println("signed");}}
