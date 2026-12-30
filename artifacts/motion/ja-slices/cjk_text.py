"""Korean and Traditional Chinese captions for the designed Slices (ja has its own ja_text.py).
Run in the working folder of phones.py, text.py and erase.py, after them:
    SLICE_LANG=ko python3 cjk_text.py         # pano-ko-final.png (+ -small)
    SLICE_LANG=ko python3 cjk_text.py save    # also the store files in app-store-screenshots/by-country/<lang ...>/,
                                               # never overwrites: the earlier version moves to old/, the new one is -v2, -v3...
System fonts: Apple SD Gothic Neo, PingFang TC. Latin and digits come from the same font.
"""
import glob, os, sys
from PIL import Image, ImageDraw, ImageFont
L=os.environ['SLICE_LANG']; W,H=1290,2796; MAXW=1060
if L=='ko': F="/System/Library/Fonts/AppleSDGothicNeo.ttc"; TI,SI=4,2          # SemiBold, Medium
else: F=glob.glob("/System/Library/AssetsV2/*/*/AssetData/PingFang.ttc")[0]; TI,SI=10,6   # PingFang TC Semibold, Medium
assert ImageFont.truetype(F,20,index=TI).getname()[0]=={'ko':'Apple SD Gothic Neo','zh-Hant':'PingFang TC'}[L]
FOLDER={'ko':'ko Korean','zh-Hant':'zh-Hant Chinese (Traditional)'}
# slice: (title lines, subtitle lines); texts from artifacts/app-store-listing-<lang>.md
C={'ko':{1:(["오늘은 건너뛰고","내일은 그대로"],["울리기 전에","먼저 알려 주는 알람"]),
         3:(["언제 울릴지","한눈에"],["모든 알람에 실시간 카운트다운.","‘울리기까지 6시간 47분’,","바로바로 갱신돼요."]),
         4:(["몇 초면 설정 끝"],[]),
         5:(["테마와 아이콘,","내 기본값까지"],[]),
         6:(["탭 한 번으로","오늘이나 내일","건너뛰기"],[]),
         7:(["필요할 때","Pro로"],["휴가 일시 정지, 알람 그룹,","맞춤 사전 알림, 테마,","나만의 사운드까지."])},
   'zh-Hant':{1:(["略過今天，","明天不怕忘"],["響鈴前，","鬧鐘會先提醒你。"]),
         3:(["隨時知道","何時響鈴"],["每個鬧鐘都有即時倒數。","「6小時47分後響鈴」","即時更新。"]),
         4:(["幾秒就設好"],[]),
         5:(["主題、App圖像、","預設值都隨你"],[]),
         6:(["點一下略過","今天或明天"],[]),
         7:(["需要時","再升級Pro"],["假期暫停、鬧鐘群組、","自訂預先提醒、主題，","還有你自己的聲音。"])}}[L]
# slice: align, title px, anchor ('top' = top of the first line, 'mid' = middle of the text block), y, title->subtitle gap
LAYOUT={1:('c',132,'top',706,100),3:('c',104,'mid',2293,70),4:('c',104,'mid',350,0),
        5:('c',104,'mid',342,0),6:('c',104,'mid',341,0),7:('l',104,'mid',2355,70)}
SUB=58; TP,SP=1.26,1.42; LEFT=114
img=Image.open(f'pano-{L}-clean.png').convert('RGB'); d=ImageDraw.Draw(img)
for k,(tl,sl) in C.items():
    al,ts,anchor,ay,gap=LAYOUT[k]; x0=(k-1)*W
    tf,sf=ImageFont.truetype(F,ts,index=TI),ImageFont.truetype(F,SUB,index=SI)
    # ideographs and hangul fill the em box: use one reference box per size, so lines keep an even pitch
    rt,rs=(f.getbbox('한國') for f in (tf,sf)); ht,hs=rt[3]-rt[1],rs[3]-rs[1]
    h=ht+(len(tl)-1)*ts*TP+((gap+hs+(len(sl)-1)*SUB*SP) if sl else 0)
    y=ay if anchor=='top' else ay-h/2; top=y; widest=0
    for lines,f,r,px,pitch,hh in [(tl,tf,rt,ts,TP,ht),(sl,sf,rs,SUB,SP,hs)]:
        for i,t in enumerate(lines):
            bb=f.getbbox(t); w=bb[2]-bb[0]; widest=max(widest,w)
            # a trailing 、，。」 leaves its empty half on the right: centre on the ink
            x=x0+(645-w/2 if al=='c' else LEFT)-bb[0]
            d.text((x,y+i*px*pitch-r[1]),t,font=f,fill=(255,255,255))
        if lines: y+=(len(lines)-1)*px*pitch+hh+gap
    print(f"slice {k}: widest {widest:.0f}, {top:.0f}..{top+h:.0f}"+("  WARNING: wider than 1060" if widest>MAXW else ""))
img.save(f'pano-{L}-final.png'); img.resize((img.width//4,img.height//4),Image.LANCZOS).save(f'pano-{L}-final-small.png')
if sys.argv[1:]==['save']:
    D=f"/Users/test/Project/alarm/artifacts/app-store-screenshots/by-country/{FOLDER[L]}/"
    def store(path):   # same rule as latin_text.py
        dd,f=os.path.split(path); b,e=os.path.splitext(f); od=os.path.join(dd,'old')
        ver=lambda n:f"{b}{'' if n==1 else f'-v{n}'}{e}"
        n=1
        while any(os.path.exists(os.path.join(x,ver(n))) for x in (dd,od)): n+=1
        for m in range(1,n):
            if os.path.exists(os.path.join(dd,ver(m))):
                os.makedirs(od,exist_ok=True); os.rename(os.path.join(dd,ver(m)),os.path.join(od,ver(m)))
        return os.path.join(dd,ver(n))
    os.makedirs(D+"1290x2796",exist_ok=True)
    for i,k in enumerate([1,2,3,7,8,4,6,5]):   # the live en upload order
        s=img.crop(((k-1)*W,0,k*W,H))
        s.save(store(D+f"1290x2796/slice-{k}-{L}-1290x2796.png"))
        s.resize((1210,2622),Image.LANCZOS).crop((2,0,1208,2622)).save(store(D+f"{i+1:02d}-slice-{k}-{L}-1206x2622.png"))
    print('saved',D)
