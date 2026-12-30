from PIL import Image,ImageFont,ImageDraw
import subprocess
from pathlib import Path
R=Path(__file__).resolve().parent
def font(size,bold=False):
    return ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if bold else '')+'.ttc',size)
small=font(20);big=font(26,True);tag=font(22,True)
steps=[
(1,'01   正面进风','小号圆弧半罩可拆，空气先经过 10 mm 滤棉。'),
(24,'02   左侧排风','橙色为闭孔泡棉。按实际间隙裁配，四边连续，不遮挡风口。'),
(48,'03   背盖维护孔','背面朝自己、USB-C 朝上时，右侧小窗看红蓝灯，Ø7 圆孔用于调压。'),
(77,'04   分层拆解','螺母先热嵌在主壳内。此处为结构示意，省略导线和胶层。'),
(116,'05   爆炸图','正面在下，背盖在上。风罩和滤棉抽屉从机身顶端滑出。'),
(159,'06   电池仓与开关','断电装配。先固定空电池座，再由内向外装开关；电芯仅展示位置。'),
(181,'07   风扇座与滤棉','风扇座缺口避开螺柱。将 78 × 78 × 10 mm 滤棉压进八个卡口。'),
(200,'08   风机定位','进风面朝滤棉，两耳对准定位销。检查侧排口，用热熔胶点固定外壳。'),
(218,'09   双板托架','充电板在高台，调压板在低台。先试对孔，再固定并整理导线。'),
(244,'10   合盖','盖板对准四角孔，交叉拧入 M2.5 × 6 薄头螺丝，螺丝头落入平底沉孔。'),
(272,'11   维护检查','确认调压孔直通螺钉、指示灯可见。模块位置为估算，先试配。'),
(304,'12   侧面检查','检查 Type-C 插头能插到底，拨柄两端行程不受阻。'),
(344,'13   可拆风罩','面板内凹，风罩外凸。两条燕尾轨对准顶端槽口，向下滑到底。')]
def label(im):
    d=ImageDraw.Draw(im)
    for left,labels in [(True,[(98,524,147,'M2.5 × 6 螺丝'),(276,565,317,'涡轮风机'),(415,532,451,'02   风扇座'),(515,469,538,'10 mm 滤棉'),(612,442,621,'04   滤棉抽屉'),(721,525,726,'06   可拆半罩')]),
                        (False,[(162,756,193,'03   背盖'),(258,739,308,'充电板 / 调压板'),(354,749,372,'05   双板托架'),(427,778,438,'拨动开关'),(494,737,493,'18650 电池仓'),(587,738,592,'01   主外壳')])]:
        for y,x0,y0,t in labels:
            x=330 if left else 947
            d.line([(x,y),(x0+(-55 if left else 55),y),(x0,y0)],fill='#9ddad7',width=2)
            d.ellipse((x0-4,y0-4,x0+4,y0+4),fill='#fbcc80')
            d.text((x+(-14 if left else 14),y),t,font=tag,fill='white',anchor='rm' if left else 'lm')
    return im
label(Image.open(R/'exploded.png')).save(R/'assembly.png')
cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x900','-r','12','-i','-','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(R/'Assembly.mp4')]
with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
    for i in range(1,397):
        im=Image.open(R/'frames'/f'f{i:04}.png').convert('RGB')
        if 124<=i<=157:label(im)
        im2=Image.new('RGB',(1280,900),'#172a34')
        im2.paste(im)
        d=ImageDraw.Draw(im2)
        _,title,detail=max(row for row in steps if row[0]<=i)
        d.text((34,809),title,font=big,fill='#a4ebe2')
        d.text((34,852),detail,font=small,fill='white')
        d.rectangle((0,895,int(1280*i/396),899),fill='#53c4b5')
        proc.stdin.write(im2.tobytes())
assert proc.returncode==0
