package com.carlshi.drone;

import java.util.Arrays;
import java.security.GeneralSecurityException;
import java.security.MessageDigest;
import javax.crypto.Cipher;
import javax.crypto.spec.SecretKeySpec;

/** Fixed-size AES-CCM interoperable with SecureLink.c. ECB is ONLY the
 * single-block primitive within CCM, never the control-message mode. */
public final class SecureCodec {
    private final Cipher aes;
    private final long boot;
    private long droneBoot,sequence,received;
    public boolean bound;
    public SecureCodec(byte[] key,long boot) throws GeneralSecurityException {
        if(key.length!=16 || boot<1 || boot>0xffffffffL) throw new IllegalArgumentException();
        this.boot=boot;
        aes=Cipher.getInstance("AES/ECB/NoPadding");
        aes.init(Cipher.ENCRYPT_MODE,new SecretKeySpec(key,"AES"));
    }
    public static void put32(byte[] p,int off,long value) {
        for(int i=0;i<4;i++) p[off+i]=(byte)(value>>>(8*i));
    }
    public static long get32(byte[] p,int off) {
        long v=0;for(int i=0;i<4;i++) v|=(p[off+i]&255L)<<(8*i);return v;
    }
    private byte[] block(byte[] p) throws GeneralSecurityException { return aes.doFinal(p); }
    private byte[] nonce(int type,long r,long d,long seq) {
        byte[] n=new byte[13];put32(n,0,r);put32(n,4,d);put32(n,8,seq);n[12]=(byte)type;return n;
    }
    private byte[] stream(byte[] n,int counter) throws GeneralSecurityException {
        byte[] b=new byte[16];b[0]=1;System.arraycopy(n,0,b,1,13);b[15]=(byte)counter;return block(b);
    }
    private byte[] mac(byte[] n,byte[] aad,byte[] plain) throws GeneralSecurityException {
        byte[] b=new byte[16];b[0]=0x59;System.arraycopy(n,0,b,1,13);b[15]=15;
        byte[] x=block(b);Arrays.fill(b,(byte)0);b[1]=9;System.arraycopy(aad,0,b,2,9);
        for(int i=0;i<16;i++) b[i]^=x[i];x=block(b);
        Arrays.fill(b,(byte)0);System.arraycopy(plain,0,b,0,15);
        for(int i=0;i<16;i++) b[i]^=x[i];return block(b);
    }
    public byte[] seal(byte[] n,byte[] aad,byte[] plain) throws GeneralSecurityException {
        byte[] out=new byte[23],m=mac(n,aad,plain),s0=stream(n,0),s1=stream(n,1);
        for(int i=0;i<15;i++) out[i]=(byte)(plain[i]^s1[i]);
        for(int i=0;i<8;i++) out[15+i]=(byte)(m[i]^s0[i]);return out;
    }
    public byte[] open(byte[] n,byte[] aad,byte[] encrypted) throws GeneralSecurityException {
        byte[] p=new byte[15],s1=stream(n,1);
        for(int i=0;i<15;i++) p[i]=(byte)(encrypted[i]^s1[i]);
        byte[] m=mac(n,aad,p),s0=stream(n,0),expected=new byte[8];
        for(int i=0;i<8;i++) expected[i]=(byte)(m[i]^s0[i]);
        if(!MessageDigest.isEqual(expected,Arrays.copyOfRange(encrypted,15,23))) {
            Arrays.fill(p,(byte)0);return null;
        }
        return p;
    }
    public byte[] control(int lh,int lv,int rh,int rv,int key) throws GeneralSecurityException {
        byte[] h=new byte[9],p=new byte[15];int type;
        if(!bound) { type=0xa0; }
        else {
            if(sequence==0xffffffffL) throw new IllegalStateException("Session exhausted");
            type=0xa2;++sequence;p[0]=0x11;p[1]=(byte)lh;p[2]=(byte)lv;p[3]=(byte)rh;p[4]=(byte)rv;p[5]=(byte)key;
        }
        h[0]=(byte)type;put32(h,1,boot);put32(h,5,bound?sequence:0);
        byte[] body=seal(nonce(type,boot,bound?droneBoot:0,bound?sequence:0),h,p);
        byte[] packet=new byte[32];System.arraycopy(h,0,packet,0,9);System.arraycopy(body,0,packet,9,23);return packet;
    }
    /** null: rejected or welcome only; payload: authenticated telemetry. */
    public byte[] receive(byte[] p) throws GeneralSecurityException {
        if(p.length!=32 || get32(p,1)!=boot) return null;
        int type=p[0]&255;long seq=get32(p,5);
        if(type==0xa1) {
            if(bound || seq==0) return null;
            byte[] plain=open(nonce(type,boot,seq,0),Arrays.copyOf(p,9),Arrays.copyOfRange(p,9,32));
            if(plain==null) return null;
            for(byte b:plain) if(b!=0) return null;
            droneBoot=seq;bound=true;return null;
        }
        if(type!=0xa3 || !bound || seq==0 || seq>sequence || seq<=received) return null;
        byte[] plain=open(nonce(type,boot,droneBoot,seq),Arrays.copyOf(p,9),Arrays.copyOfRange(p,9,32));
        if(plain!=null) received=seq;return plain;
    }
    public static String hex(byte[] data) {
        char[] h="0123456789ABCDEF".toCharArray(),s=new char[data.length*2];
        for(int i=0;i<data.length;i++){s[2*i]=h[(data[i]>>>4)&15];s[2*i+1]=h[data[i]&15];}return new String(s);
    }
    public static byte[] unhex(String value) {
        if((value.length()&1)!=0) throw new IllegalArgumentException();
        byte[] b=new byte[value.length()/2];
        for(int i=0;i<b.length;i++) {
            int a=Character.digit(value.charAt(i*2),16),c=Character.digit(value.charAt(i*2+1),16);
            if(a<0 || c<0) throw new IllegalArgumentException();b[i]=(byte)((a<<4)|c);
        }return b;
    }
}
