package com.carlshi.drone;

import android.app.Activity;
import android.media.*;
import android.os.Handler;
import android.os.Looper;
import java.io.*;
import org.json.JSONObject;
import org.vosk.Model;
import org.vosk.Recognizer;

/** One bounded recording per request. Native recognition runs off the UI thread. */
final class VoiceInput {
    interface Result { void complete(String text, String error); }
    private final Activity activity;
    private final Handler main=new Handler(Looper.getMainLooper());
    private volatile boolean cancelled;
    private boolean busy;
    VoiceInput(Activity activity){this.activity=activity;}
    void cancel(){cancelled=true;}
    synchronized boolean start(Runnable recording, Result result){
        if(busy)return false;
        busy=true;cancelled=false;
        new Thread(()->{
            String text="",error=null;
            AudioRecord recorder=null;
            try {
                File directory=new File(activity.getFilesDir(),"vosk-cn-0.22");
                copy("model-cn",directory);
                if(cancelled)return;
                try(Model model=new Model(directory.getAbsolutePath());
                    Recognizer recognizer=new Recognizer(model,16000)){
                    int size=Math.max(6400,AudioRecord.getMinBufferSize(16000,AudioFormat.CHANNEL_IN_MONO,AudioFormat.ENCODING_PCM_16BIT));
                    recorder=new AudioRecord(MediaRecorder.AudioSource.VOICE_RECOGNITION,16000,AudioFormat.CHANNEL_IN_MONO,AudioFormat.ENCODING_PCM_16BIT,size);
                    if(recorder.getState()!=AudioRecord.STATE_INITIALIZED)throw new IOException("麦克风不可用");
                    recorder.startRecording();
                    if(recorder.getRecordingState()!=AudioRecord.RECORDSTATE_RECORDING)throw new IOException("录音启动失败");
                    main.post(()->{if(!cancelled)recording.run();});
                    short[] buffer=new short[1600];StringBuilder words=new StringBuilder();int samples=0;
                    while(!cancelled&&samples<48000){
                        int n=recorder.read(buffer,0,Math.min(buffer.length,48000-samples));
                        if(n<=0)throw new IOException("录音中断");
                        samples+=n;
                        if(recognizer.acceptWaveForm(buffer,n))words.append(new JSONObject(recognizer.getResult()).optString("text"));
                    }
                    words.append(new JSONObject(recognizer.getFinalResult()).optString("text"));
                    text=words.toString().replaceAll("\\s+","").trim();
                }
            }catch(Exception|LinkageError e){error="语音启动失败，请检查麦克风权限或重新安装";}
            finally {
                if(recorder!=null){try{recorder.stop();}catch(Exception ignored){}recorder.release();}
                final String phrase=text,problem=error;
                main.post(()->{synchronized(this){busy=false;}if(!cancelled)result.complete(phrase,problem);});
            }
        },"offline-voice").start();
        return true;
    }
    private void copy(String asset,File target)throws IOException{
        String[] children=activity.getAssets().list(asset);
        if(children!=null&&children.length>0){
            if(!target.isDirectory()&&!target.mkdirs())throw new IOException();
            for(String child:children)copy(asset+"/"+child,new File(target,child));
        }else if(!target.isFile()){
            File temporary=new File(target.getPath()+".tmp");
            try(InputStream in=activity.getAssets().open(asset);OutputStream out=new FileOutputStream(temporary)){
                byte[] bytes=new byte[16384];int n;while((n=in.read(bytes))!=-1)out.write(bytes,0,n);
            }
            if(!temporary.renameTo(target))throw new IOException();
        }
    }
}
