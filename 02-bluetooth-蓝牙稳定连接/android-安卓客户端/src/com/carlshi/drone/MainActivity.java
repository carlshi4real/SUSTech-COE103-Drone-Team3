package com.carlshi.drone;

import android.Manifest;
import android.app.*;
import android.os.*;
import android.content.*;
import android.content.pm.PackageManager;
import android.bluetooth.*;
import android.bluetooth.le.*;
import android.graphics.*;
import android.view.*;
import android.widget.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import org.json.JSONObject;

/** Offline BLE client. No Internet permission, telemetry upload or embedded control key. */
public class MainActivity extends Activity {
    private static final UUID SERVICE=uuid("fff0"),NOTIFY=uuid("fff1"),WRITE=uuid("fff2"),CCC=uuid("2902");
    private static UUID uuid(String shortId){return UUID.fromString("0000"+shortId+"-0000-1000-8000-00805f9b34fb");}
    private final Handler handler=new Handler(Looper.getMainLooper());
    private BluetoothAdapter adapter;private BluetoothGatt gatt;
    private BluetoothGattCharacteristic writer;
    private SecureCodec codec;
    private TextView status,telemetry,identity;
    private Button arm,claim,release,land,stop;
    private CheckBox bench;
    private Stick left,right;
    private LinearLayout devices,pairPage,controlPage,settingsPage;
    private Button pairTab,controlTab,settingsTab,screenshot,flip,flightFlip;
    private View pageRoot;
    private VoiceInput voice;
    private TextView voiceStatus;
    private boolean voiceControlAtStart;
    private boolean savingScreenshot;
    private final ArrayList<Button> tapButtons=new ArrayList<>();
    private long tapUntil;
    private int tapAxis,tapSign;
    private boolean scanning,ready,writing,foreground;
    private int mtu=23,flags,pendingCommand;
    private long lastTelemetry,writeStart,sessionStart;
    private final ArrayDeque<byte[]> chunks=new ArrayDeque<>();
    private final Set<String> found=new HashSet<>();
    private final StringBuilder incoming=new StringBuilder();private boolean inFrame;
    private String name="未导入设备",code="------";
    @Override public void onCreate(Bundle state){
        super.onCreate(state);getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        adapter=((BluetoothManager)getSystemService(BLUETOOTH_SERVICE)).getAdapter();
        ScrollView scroll=new ScrollView(this);LinearLayout base=new LinearLayout(this);base.setOrientation(1);base.setPadding(dp(20),dp(18),dp(20),dp(24));base.setBackgroundColor(Color.rgb(246,248,250));scroll.addView(base);setContentView(scroll);pageRoot=scroll;
        TextView title=text(base,"无人机 · 蓝牙控制",24);title.setTypeface(null,1);
        identity=text(base,"",16);status=text(base,"先导入本机控制配置，再扫描连接。",16);
        LinearLayout navigation=new LinearLayout(this);base.addView(navigation);
        pairTab=button(navigation,"配对",()->showPage(false));
        controlTab=button(navigation,"控制",()->showPage(true));
        settingsTab=button(navigation,"设置",()->selectPage(2));
        settingsPage=new LinearLayout(this);settingsPage.setOrientation(1);base.addView(settingsPage);
        text(settingsPage,"设置与工具",21);
        screenshot=button(settingsPage,"保存当前页面截图",this::saveScreenshot);
        Switch screen=new Switch(this);screen.setText("保持屏幕常亮");screen.setChecked(getPreferences(0).getBoolean("keepScreen",true));settingsPage.addView(screen);
        screen.setOnCheckedChangeListener((v,on)->{getPreferences(0).edit().putBoolean("keepScreen",on).apply();if(on)getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);else getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);});
        if(!screen.isChecked())getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        text(settingsPage,"控制配置",18);
        text(settingsPage,"在配对页导入密钥文件。识别码用于核对设备。",14);
        text(settingsPage,"操作说明",18);
        text(settingsPage,"认证成功后进入控制页，在飞机锁定时选择手机接管。地面测试前拆下桨叶。",14);
        pairPage=new LinearLayout(this);pairPage.setOrientation(1);base.addView(pairPage);
        controlPage=new LinearLayout(this);controlPage.setOrientation(1);base.addView(controlPage);
        text(pairPage,"设备配对",21);
        text(pairPage,"导入配置后选择自己的蓝牙设备。认证成功后，进入控制页。",14);
        text(controlPage,"飞行控制",21);
        telemetry=text(controlPage,"尚无认证遥测",15);
        button(pairPage,"导入控制配置",()->{Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT).setType("*/*").addCategory(Intent.CATEGORY_OPENABLE);startActivityForResult(i,7);});
        button(pairPage,"扫描蓝牙设备",this::scan);
        button(pairPage,"断开连接",this::disconnect);
        devices=new LinearLayout(this);devices.setOrientation(1);pairPage.addView(devices);
        bench=new CheckBox(this);bench.setText("已拆桨，进行地面测试");controlPage.addView(bench);bench.setOnCheckedChangeListener((v,b)->refresh());
        LinearLayout actions=new LinearLayout(this);controlPage.addView(actions);
        claim=button(actions,"手机接管",()->command(9));release=button(actions,"交还遥控器",()->command(10));
        LinearLayout flight=new LinearLayout(this);controlPage.addView(flight);
        arm=button(flight,"解锁",()->new AlertDialog.Builder(this).setMessage("确认已拆桨，摇杆回中后进入就绪状态？").setPositiveButton("确认",(d,w)->command(1)).setNegativeButton("取消",null).show());
        land=button(flight,"降落",()->command(11));
        stop=button(controlPage,"紧急停机",()->new AlertDialog.Builder(this).setMessage("立即停止电机，空中会坠落。确认执行？").setPositiveButton("停机",(d,w)->command(2)).setNegativeButton("取消",null).show());
        flip=button(controlPage,"前滚翻（地面自检）",()->command(12));
        flightFlip=button(controlPage,"向前翻滚",()->{
            if (canRequestFlightFlip()) command(12);
        });
        text(controlPage,"向前翻滚仅在配套飞控确认可执行时可用。",13);
        LinearLayout cockpit=new LinearLayout(this);controlPage.addView(cockpit);
        LinearLayout sticks=new LinearLayout(this);cockpit.addView(sticks,new LinearLayout.LayoutParams(0,-2,1));
        left=new Stick(this,"升降 / 转向");right=new Stick(this,"前后 / 左右");
        int stickHeight=(int)(200*getResources().getDisplayMetrics().density);
        sticks.addView(left,new LinearLayout.LayoutParams(0,stickHeight,1));sticks.addView(right,new LinearLayout.LayoutParams(0,stickHeight,1));
        LinearLayout taps=new LinearLayout(this);taps.setOrientation(1);cockpit.addView(taps,new LinearLayout.LayoutParams(0,-2,1));
        voice=new VoiceInput(this);
        voiceStatus=text(taps,"离线语音：向前、向后、停止",14);
        button(taps,"说一句（录音 3 秒）",this::startVoice);
        text(taps,"点按操控 · 每次 0.3 秒",16);
        String[][] labels={{"上升","下降"},{"向左","向右"},{"向前","向后"},{"左转","右转"}};
        int[] axes={1,2,3,0};int[][] signs={{1,-1},{-1,1},{1,-1},{-1,1}};
        for(int i=0;i<labels.length;i++){
            LinearLayout row=new LinearLayout(this);taps.addView(row);
            for(int j=0;j<2;j++){final int axis=axes[i],sign=signs[i][j];tapButtons.add(button(row,labels[i][j],()->startTap(axis,sign)));}
        }
        button(taps,"方向回中",()->{tapUntil=0;left.center();right.center();});
        text(controlPage,"松手回中。切到后台或断连后停止发送；无人机端超时触发降落处理。",13);
        loadIdentity();showPage(false);refresh();
    }
    private void showPage(boolean control){
        selectPage(control?1:0);
    }
    private void selectPage(int page){
        if(voice!=null)voice.cancel();
        tapUntil=0;
        setRequestedOrientation(page==1?android.content.pm.ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE:android.content.pm.ActivityInfo.SCREEN_ORIENTATION_PORTRAIT);
        if(controlPage==null)return;
        if(left!=null){left.center();right.center();}
        pairPage.setVisibility(page==0?View.VISIBLE:View.GONE);
        settingsPage.setVisibility(page==2?View.VISIBLE:View.GONE);
        controlPage.setVisibility(page==1?View.VISIBLE:View.GONE);
        pairTab.setEnabled(page!=0);controlTab.setEnabled(page!=1);settingsTab.setEnabled(page!=2);
    }
    private void saveScreenshot(){
        if(savingScreenshot||pageRoot.getWidth()==0||pageRoot.getHeight()==0)return;
        // Capture the visible page only; credentials are never rendered by this UI.
        Bitmap image=Bitmap.createBitmap(pageRoot.getWidth(),pageRoot.getHeight(),Bitmap.Config.ARGB_8888);
        pageRoot.draw(new Canvas(image));savingScreenshot=true;screenshot.setEnabled(false);
        new Thread(()->{
            android.net.Uri uri=null;File file=null;String result;
            try{
                String filename="Drone_"+new java.text.SimpleDateFormat("yyyyMMdd_HHmmss_SSS",Locale.ROOT).format(new Date())+".png";
                if(Build.VERSION.SDK_INT>=29){
                    ContentValues values=new ContentValues();values.put("_display_name",filename);values.put("mime_type","image/png");values.put("relative_path","Pictures/DroneControl");values.put("is_pending",1);
                    uri=getContentResolver().insert(android.provider.MediaStore.Images.Media.EXTERNAL_CONTENT_URI,values);
                    if(uri==null)throw new IOException("无法创建图片");
                    try(OutputStream out=getContentResolver().openOutputStream(uri)){
                        if(out==null||!image.compress(Bitmap.CompressFormat.PNG,100,out))throw new IOException("保存失败");
                    }
                    ContentValues done=new ContentValues();done.put("is_pending",0);getContentResolver().update(uri,done,null,null);
                    result="截图已保存到相册 Pictures/DroneControl";
                }else{
                    File dir=getExternalFilesDir(Environment.DIRECTORY_PICTURES);
                    if(dir==null)throw new IOException("图片目录不可用");
                    if(!dir.isDirectory()&&!dir.mkdirs())throw new IOException("无法创建图片目录");
                    file=new File(dir,filename);
                    try(OutputStream out=new FileOutputStream(file)){if(!image.compress(Bitmap.CompressFormat.PNG,100,out))throw new IOException("保存失败");}
                    result="截图已保存："+file.getAbsolutePath();
                }
            }catch(Exception e){
                if(uri!=null)try{getContentResolver().delete(uri,null,null);}catch(Exception ignored){}
                if(file!=null)file.delete();result="截图失败："+e.getMessage();
            }finally{image.recycle();}
            final String notice=result;handler.post(()->{savingScreenshot=false;screenshot.setEnabled(true);Toast.makeText(this,notice,Toast.LENGTH_LONG).show();});
        },"page-screenshot").start();
    }
    private int dp(int value){return Math.round(value*getResources().getDisplayMetrics().density);}
    private TextView text(LinearLayout parent,String value,int size){TextView t=new TextView(this);t.setText(value);t.setTextSize(size);t.setTextColor(Color.rgb(30,45,60));t.setPadding(0,dp(7),0,dp(7));t.setLineSpacing(dp(3),1);parent.addView(t);return t;}
    private Button button(LinearLayout parent,String label,Runnable r){Button b=new Button(this);b.setText(label);b.setOnClickListener(v->r.run());b.setAllCaps(false);b.setTextSize(15);b.setMinHeight(dp(48));LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(parent.getOrientation()==LinearLayout.HORIZONTAL?0:-1,-2,parent.getOrientation()==LinearLayout.HORIZONTAL?1:0);lp.setMargins(dp(2),dp(3),dp(2),dp(3));parent.addView(b,lp);return b;}
    private void loadIdentity(){name=getPreferences(0).getString("name","未导入设备");code=getPreferences(0).getString("code","------");identity.setText(name+" · 识别码 "+code+"\n指纹 "+getPreferences(0).getString("fingerprint","--------"));}
    private void message(String s){status.setText(s);}
    private boolean permissions(){
        String[] p=Build.VERSION.SDK_INT>=31?new String[]{"android.permission.BLUETOOTH_SCAN","android.permission.BLUETOOTH_CONNECT"}:new String[]{Manifest.permission.ACCESS_FINE_LOCATION};
        for(String x:p)if(checkSelfPermission(x)!=PackageManager.PERMISSION_GRANTED){requestPermissions(p,8);return false;}return true;
    }
    private void scan(){
        if(!permissions())return;
        if(adapter==null){message("此手机不支持蓝牙");return;}
        if(!adapter.isEnabled()){startActivity(new Intent(BluetoothAdapter.ACTION_REQUEST_ENABLE));return;}
        if(getPreferences(0).getString("key","").isEmpty()){message("请先导入控制配置文件");return;}
        disconnect();devices.removeAllViews();found.clear();scanning=true;
        adapter.getBluetoothLeScanner().startScan(scanCallback);message("正在扫描；请选择自己的 CH9141 设备");
        handler.postDelayed(()->{stopScan();if(found.isEmpty())message("未找到设备，请检查无人机电源、蓝牙及定位开关。");},10000);
    }
    private void stopScan(){if(scanning&&adapter!=null){try{adapter.getBluetoothLeScanner().stopScan(scanCallback);}catch(Exception ignored){}scanning=false;}}
    private final ScanCallback scanCallback=new ScanCallback(){
        @Override public void onScanResult(int type,ScanResult result){handler.post(()->{
            if(!scanning)return;BluetoothDevice d=result.getDevice();String address=d.getAddress();if(!found.add(address))return;
            String n=d.getName();button(devices,(n==null?"未命名设备":n)+"\n"+address,()->connect(d));
        });}
        @Override public void onScanFailed(int error){handler.post(()->{scanning=false;message("扫描失败："+error);});}
    };
    private void connect(BluetoothDevice device){
        stopScan();disconnect();message("正在连接…");
        gatt=device.connectGatt(this,false,callback,BluetoothDevice.TRANSPORT_LE);
    }
    private final BluetoothGattCallback callback=new BluetoothGattCallback(){
        @Override public void onConnectionStateChange(BluetoothGatt g,int status,int state){handler.post(()->{
            if(g!=gatt)return;
            if(status==BluetoothGatt.GATT_SUCCESS&&state==BluetoothProfile.STATE_CONNECTED){if(!g.requestMtu(185))g.discoverServices();}
            else {message("连接已断开（"+status+"）");disconnect();}
        });}
        @Override public void onMtuChanged(BluetoothGatt g,int value,int status){handler.post(()->{if(g!=gatt)return;mtu=status==0?value:23;g.discoverServices();});}
        @Override public void onServicesDiscovered(BluetoothGatt g,int status){handler.post(()->{
            if(g!=gatt)return;BluetoothGattService s=g.getService(SERVICE);
            if(status!=0||s==null){message("设备没有 CH9141 FFF0 服务");disconnect();return;}
            writer=s.getCharacteristic(WRITE);BluetoothGattCharacteristic n=s.getCharacteristic(NOTIFY);
            if(writer==null||n==null){message("缺少蓝牙收发通道");disconnect();return;}
            BluetoothGattDescriptor d=n.getDescriptor(CCC);
            if(d==null||!g.setCharacteristicNotification(n,true)){message("无法开启数据通知");disconnect();return;}
            d.setValue((n.getProperties()&BluetoothGattCharacteristic.PROPERTY_NOTIFY)!=0?BluetoothGattDescriptor.ENABLE_NOTIFICATION_VALUE:BluetoothGattDescriptor.ENABLE_INDICATION_VALUE);
            if(!g.writeDescriptor(d)){message("通知配置失败");disconnect();}
        });}
        @Override public void onDescriptorWrite(BluetoothGatt g,BluetoothGattDescriptor d,int status){handler.post(()->{
            if(g!=gatt)return;
            if(status!=0){message("通知配置失败："+status);disconnect();return;}
            try{
                long boot=getPreferences(0).getLong("boot",0)+1;
                if(boot>0xffffffffL||!getPreferences(0).edit().putLong("boot",boot).commit())throw new IOException("启动计数保存失败");
                codec=new SecureCodec(SecureCodec.unhex(getPreferences(0).getString("key","")),boot);
                ready=true;sessionStart=SystemClock.elapsedRealtime();message("蓝牙已连接，正在认证…");refresh();
            }catch(Exception e){message("控制配置错误："+e.getMessage());disconnect();}
        });}
        @Override public void onCharacteristicChanged(BluetoothGatt g,BluetoothGattCharacteristic c){byte[] bytes=c.getValue().clone();handler.post(()->{if(g==gatt)receive(bytes);});}
        @Override public void onCharacteristicWrite(BluetoothGatt g,BluetoothGattCharacteristic c,int status){handler.post(()->{
            if(g!=gatt)return;writing=false;
            if(status!=0){message("数据发送失败："+status);disconnect();return;}writeNext();
        });}
    };
    private boolean enqueue(byte[] frame){
        if(!ready||writing||!chunks.isEmpty())return false;
        byte[] data=("["+SecureCodec.hex(frame)+"]").getBytes(StandardCharsets.US_ASCII);
        int size=Math.max(20,mtu-3);
        for(int i=0;i<data.length;i+=size)chunks.add(Arrays.copyOfRange(data,i,Math.min(data.length,i+size)));
        writeNext();return true;
    }
    private void writeNext(){
        if(gatt==null||writer==null||writing||chunks.isEmpty())return;
        writer.setWriteType((writer.getProperties()&BluetoothGattCharacteristic.PROPERTY_WRITE)!=0?BluetoothGattCharacteristic.WRITE_TYPE_DEFAULT:BluetoothGattCharacteristic.WRITE_TYPE_NO_RESPONSE);
        writer.setValue(chunks.remove());writing=true;writeStart=SystemClock.elapsedRealtime();
        if(!gatt.writeCharacteristic(writer)){writing=false;message("蓝牙写入忙，请重连");disconnect();}
    }
    private void receive(byte[] bytes){
        for(byte v:bytes){char c=(char)(v&255);
            if(c=='['){inFrame=true;incoming.setLength(0);continue;}
            if(!inFrame)continue;
            if(c==']'){
                inFrame=false;if(incoming.length()!=64)continue;
                try{byte[] p=codec.receive(SecureCodec.unhex(incoming.toString()));if(p!=null)updateTelemetry(p);}catch(Exception ignored){}
                continue;
            }
            if(Character.digit(c,16)<0||incoming.length()>=64){inFrame=false;continue;}incoming.append(c);
        }
    }
    private static int s16(byte[] p,int i){return (short)((p[i]&255)|((p[i+1]&255)<<8));}
    private void updateTelemetry(byte[] p){
        flags=p[14]&255;lastTelemetry=SystemClock.elapsedRealtime();int run=(flags>>1)&3;
        telemetry.setText(String.format(Locale.ROOT,"电压 %.2f V · 高度 %d cm\n横滚 %.1f° · 俯仰 %.1f°\n控制：%s · %s",((p[2]&255)|((p[3]&255)<<8))/1000.0,(int)SecureCodec.get32(p,10),s16(p,4)/10.0,s16(p,6)/10.0,(flags&1)!=0?"手机":"遥控器",run==0?"锁定":run==1?"就绪":"运行"));
        if((pendingCommand==9&&(flags&1)!=0)||(pendingCommand==10&&(flags&1)==0)||
           (pendingCommand==1&&run!=0)||(pendingCommand==2&&run==0)||(pendingCommand==11&&(flags&8)!=0))pendingCommand=0;
        if ((flags&16)!=0) {
            String[] phases={"等待触发","模拟旋转","模拟恢复","自检通过","未通过：请放平机身并检查连接"};
            int phase=(flags>>5)&7;
            message("LIVE · 前滚翻自检："+(phase<phases.length?phases[phase]:"未知状态"));
        } else message((flags&8)!=0?"降落保护已触发，落地后重新选择控制模式":"LIVE · 加密认证正常");
        refresh();
    }
    private boolean voiceAllowed(){return foreground&&controlPage.getVisibility()==View.VISIBLE&&live()&&(flags&1)!=0&&(flags&8)==0&&((flags>>1)&3)!=0&&bench.isChecked()&&pendingCommand==0;}
    private void startVoice(){
        if(checkSelfPermission(Manifest.permission.RECORD_AUDIO)!=PackageManager.PERMISSION_GRANTED){requestPermissions(new String[]{Manifest.permission.RECORD_AUDIO},9);voiceStatus.setText("允许麦克风后，再点一次说话");return;}
        voiceControlAtStart=voiceAllowed();
        boolean started=voice.start(()->voiceStatus.setText("正在录音 3 秒，请说一句"),(phrase,error)->{
            if(error!=null){voiceStatus.setText(error);return;}
            if(!phrase.equals("向前")&&!phrase.equals("向后")&&!phrase.equals("停止")){voiceStatus.setText("未匹配口令："+phrase);return;}
            if(!voiceControlAtStart||!voiceAllowed()){voiceStatus.setText("识别到 "+phrase+" · 仅试读");return;}
            if(phrase.equals("停止")){tapUntil=0;left.center();right.center();}
            else if(left.x==0&&left.y==0&&right.x==0&&right.y==0)startTap(3,phrase.equals("向前")?1:-1);
            else {voiceStatus.setText("请先松开摇杆");return;}
            voiceStatus.setText("已执行："+phrase);
        });
        if(started)voiceStatus.setText("正在准备离线模型，请稍候");
    }
    private void startTap(int axis,int sign){
        if(!live()||(flags&1)==0||(flags&8)!=0||((flags>>1)&3)==0||!bench.isChecked()||pendingCommand!=0)return;
        left.center();right.center();tapAxis=axis;tapSign=sign;tapUntil=SystemClock.elapsedRealtime()+300;
    }
    private void command(int key){if(voice!=null)voice.cancel();tapUntil=0;if(!ready||!codec.bound)return;left.center();right.center();pendingCommand=key;}
    private final Runnable tick=new Runnable(){public void run(){
        if(!foreground)return;
        try{
            if(ready&&codec!=null){
                long now=SystemClock.elapsedRealtime();
                if((lastTelemetry!=0&&now-lastTelemetry>1000)||(lastTelemetry==0&&now-sessionStart>10000)){message("认证回传超时，已停止发送");disconnect();}
                else if(writing&&now-writeStart>1500){message("蓝牙发送超时");disconnect();}
                else if(!writing&&chunks.isEmpty()){
                    boolean canMove=live()&&(flags&1)!=0&&(flags&8)==0&&((flags>>1)&3)!=0&&bench.isChecked();
                    int lh=canMove?Math.round(left.x*30):0,lv=canMove?Math.round(-left.y*40):0;
                    int rh=canMove?Math.round(right.x*20):0,rv=canMove?Math.round(-right.y*20):0;
                    if(canMove&&now<tapUntil&&left.x==0&&left.y==0&&right.x==0&&right.y==0){
                        if(tapAxis==0)lh=8*tapSign;else if(tapAxis==1)lv=10*tapSign;else if(tapAxis==2)rh=5*tapSign;else rv=5*tapSign;
                    }else tapUntil=0;
                    if (pendingCommand==12 && (flags&16)==0 &&
                        (!live() || (flags&0x99)!=0x81 || ((flags>>1)&3)!=2 || bench.isChecked()))
                        pendingCommand=0;
                    if (enqueue(codec.control(lh,lv,rh,rv,pendingCommand)) && pendingCommand==12)
                        pendingCommand=0;
                }
                if(codec!=null&&codec.bound&&!live()){message(lastTelemetry==0?"会话已建立，等待认证遥测…":"认证数据超时，请保持摇杆回中");refresh();}
            }
        }catch(Exception e){message("发送失败，请重新连接");disconnect();}
        handler.postDelayed(this,100);
    }};
    private boolean live(){return ready&&lastTelemetry!=0&&SystemClock.elapsedRealtime()-lastTelemetry<750;}
    private boolean canRequestFlightFlip(){
        // Bit 4 marks the existing bench mode. In normal mode bit 7 is
        // reserved for a flight controller that currently permits a flip.
        return live() && (flags&0x99)==0x81 && ((flags>>1)&3)==2
            && !bench.isChecked() && pendingCommand==0
            && left.x==0 && left.y==0 && right.x==0 && right.y==0;
    }
    private void refresh(){
        if(arm==null)return;boolean live=live(),owner=(flags&1)!=0,stopped=((flags>>1)&3)==0,test=bench.isChecked();
        claim.setEnabled(live&&stopped);release.setEnabled(live&&owner&&stopped);
        boolean flipBench=(flags&16)!=0;
        int flipPhase=(flags>>5)&7;
        flip.setEnabled(live&&owner&&stopped&&flipBench&&(flags&8)==0&&flipPhase!=1&&flipPhase!=2);
        flightFlip.setEnabled(canRequestFlightFlip());
        arm.setEnabled(live&&owner&&stopped&&(flags&8)==0&&test&&!flipBench);
        land.setEnabled(live&&owner&&!stopped);stop.setEnabled(live&&owner&&!stopped);
        boolean move=live&&owner&&!stopped&&(flags&8)==0&&test;
        for(Button b:tapButtons)b.setEnabled(move);
        left.setEnabled(move);right.setEnabled(move);if(!move){left.center();right.center();}
    }
    private void disconnect(){
        if(voice!=null)voice.cancel();tapUntil=0;stopScan();ready=false;writing=false;chunks.clear();pendingCommand=flags=0;lastTelemetry=0;codec=null;incoming.setLength(0);inFrame=false;mtu=23;
        if(left!=null){left.center();right.center();}
        BluetoothGatt old=gatt;gatt=null;if(old!=null){try{old.disconnect();old.close();}catch(Exception ignored){}}
        refresh();
    }
    @Override public void onResume(){super.onResume();foreground=true;handler.removeCallbacks(tick);handler.post(tick);}
    @Override public void onPause(){foreground=false;handler.removeCallbacks(tick);disconnect();super.onPause();}
    @Override protected void onActivityResult(int request,int result,Intent data){
        super.onActivityResult(request,result,data);if(request!=7||result!=RESULT_OK||data==null)return;
        try(InputStream in=getContentResolver().openInputStream(data.getData())){
            ByteArrayOutputStream out=new ByteArrayOutputStream();byte[] b=new byte[512];int n;
            while((n=in.read(b))>0){out.write(b,0,n);if(out.size()>4096)throw new IOException("配置文件过大");}
            JSONObject p=new JSONObject(new String(out.toByteArray(),StandardCharsets.UTF_8));
            String key=p.getString("key").toLowerCase(Locale.ROOT);if(SecureCodec.unhex(key).length!=16||p.getInt("version")!=1)throw new IOException("配置版本或密钥格式不正确");
            String old=getPreferences(0).getString("key","");
            byte[] k=SecureCodec.unhex(key);
            java.security.MessageDigest hash=java.security.MessageDigest.getInstance("SHA-256");hash.update("SL-display-v1".getBytes(StandardCharsets.US_ASCII));hash.update(k);
            String fingerprint=SecureCodec.hex(hash.digest()).substring(0,8);
            android.content.SharedPreferences.Editor e=getPreferences(0).edit().putString("key",key).putString("name",p.getString("name")).putString("code",p.getString("code")).putString("fingerprint",fingerprint);
            if(!old.equals(key))e.putLong("boot",0);
            if(!e.commit())throw new IOException("配置保存失败");loadIdentity();message("配置已导入，请扫描连接自己的设备。");
        }catch(Exception e){message("导入失败："+e.getMessage());}
    }
    private static final class Stick extends View {
        float x,y;private int pointer=-1;private final String label;private final Paint paint=new Paint(3);
        Stick(Context c,String label){super(c);this.label=label;}
        void center(){x=y=0;pointer=-1;invalidate();}
        @Override public boolean onTouchEvent(android.view.MotionEvent e){
            if(!isEnabled())return false;
            if(e.getActionMasked()==MotionEvent.ACTION_DOWN)pointer=e.getPointerId(0);
            if(e.getActionMasked()==MotionEvent.ACTION_UP||e.getActionMasked()==MotionEvent.ACTION_CANCEL||
               (e.getActionMasked()==MotionEvent.ACTION_POINTER_UP&&e.getPointerId(e.getActionIndex())==pointer)){center();getParent().requestDisallowInterceptTouchEvent(false);return true;}
            int index=e.findPointerIndex(pointer);if(index<0)return true;
            getParent().requestDisallowInterceptTouchEvent(true);
            float r=Math.min(getWidth(),getHeight()-40)*.38f,cx=getWidth()/2f,cy=getHeight()/2f;
            x=(e.getX(index)-cx)/r;y=(e.getY(index)-cy)/r;float length=(float)Math.sqrt(x*x+y*y);if(length>1){x/=length;y/=length;}
            if(Math.abs(x)<.08f)x=0;if(Math.abs(y)<.08f)y=0;invalidate();return true;
        }
        @Override protected void onDraw(Canvas c){
            float cx=getWidth()/2f,cy=getHeight()/2f,r=Math.min(getWidth(),getHeight()-40)*.38f;
            paint.setColor(isEnabled()?0xffdde8f0:0xffeeeeee);c.drawCircle(cx,cy,r,paint);
            paint.setColor(isEnabled()?0xff23658a:0xffaaaaaa);c.drawCircle(cx+x*r,cy+y*r,r*.25f,paint);
            paint.setColor(0xff333333);paint.setTextSize(24);paint.setTextAlign(Paint.Align.CENTER);c.drawText(label,cx,28,paint);
        }
    }
}
