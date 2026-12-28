"""把共同編輯表（Google 試算表「戈22_海選支援項目與負責人」）的內容寫進公告頁 #hxwork，分「前期準備」與「當天配置」兩段。
用法：python -X utf8 src/sync_hxwork.py
資料先手動抄進下面 PREP / ONSITE（從 Drive 讀表的結果），之後「同步」就只改這兩個表再跑一次。
規則：已認領 → 綠；有名字但不是已認領 → 藍（祕書長暫排）；沒名字 → 紅虛線「待認領」。備註不放電話、金額、成本。
"""
import pathlib, re, html

ROOT = pathlib.Path(__file__).resolve().parent.parent
IDX = ROOT / "index.html"
DATE = "2026-12-28"

# ---------- 前期準備（試算表 12/21 晚） ----------
# (項次, 分區, 準備項目, 要做什麼, 戈21 做法, 工作人員, 狀態, 完成期限, 備註)
PREP = [
    (18, "報名與海選衣服", "報名表單及收錢", "報名平台、收費，欄位：尺寸、班別、緊急聯絡人", "", "Jessie", "已認領", "", "戈22 新增"),
    (9, "報名與海選衣服", "海選衣服、褲子、袖套及帽子", "下單製作，海選當天發", "育惠、安安（200 件）", "Vinka", "已認領", "2027-01-31", "確認品項與數量"),
    (1, "醫療與安全", "AED 工作人員", "借 AED，找有急救證照的人 2 位", "施齡依（4 位）", "Michelle", "已認領", "", "兩位工作人員由 Michelle 安排"),
    (14, "醫療與安全", "醫藥箱", "折返點與終點各一箱", "Molin", "Michelle", "祕書長暫排", "", "購買或借用"),
    (5, "醫療與安全", "買保險", "活動當天的意外險", "玉玲；Melody、Ivy", "Jessie", "已認領", "", "富邦產險投保中"),
    (17, "起跑與賽道", "場地", "道南河濱公園，向水利工程處申請場地", "", "Grace", "已認領", "", "Grace 12/28 送出場地申請，等核准"),
    (2, "起跑與賽道", "鳴槍的道具", "起跑發令用具，需要 8 個", "安安；韋志、Jerry", "豆爸", "已認領", "", "完成：8 個豆爸已經找到"),
    (11, "起跑與賽道", "折返點（橡皮圈）", "折返信物", "眾點；小布、三爪", "Amy", "已認領", "", ""),
    (12, "起跑與賽道", "折返點工作人員", "折返點發信物、計時", "眾點；小布、三爪", "星星", "待認領", "", "確認是否需要折返點發信物"),
    (15, "起跑與賽道", "配速與前導", "配速員穿不同顏色的衣服，以 12K 為主，6 分 30 秒配速並在前面帶隊", "BC 隊，12 位配速", "Jessie、星星", "祕書長暫排", "", "不用氣球"),
    (10, "起跑與賽道", "計時廠商", "選晶片計時廠商、簽約，沿用或比價", "惠卿；眾點資訊", "星星", "祕書長暫排", "2027-01-31", "廠商名稱、進行簽約"),
    (24, "起跑與賽道", "帳篷及桌椅", "大帳 3 頂（3M×3M 兩頂、4M×4M 一頂）、小帳 1 頂、桌子 5 張、椅子 8 張", "眾點資訊", "George", "祕書長暫排", "", "大帳 3M×3M 已有 2 頂，另一頂 4M×4M 由 Michelle 協助；桌子已有 2 張，還缺 3 張；小帳與椅子已有"),
    (25, "起跑與賽道", "號碼布加晶片", "報名名單給計時廠商做號碼布與晶片", "眾點資訊", "星星", "祕書長暫排", "", "確認何時要提供名單"),
    (7, "報到、補給與早餐", "補給品", "水、運動飲料、水果，列清單附圖", "湯馬", "豆爸、豆媽", "已認領", "", "香蕉、運動飲料、礦泉水、小番茄、水杯"),
    (8, "報到、補給與早餐", "早餐", "海選後的早餐", "Fotin", "Amy", "已認領", "", "飯糰、豆漿，用訂的"),
    (3, "攝影與宣傳", "攝影", "起跑、折返、終點的攝影 1 人", "韋志；玉玲", "牛浩軒", "已認領", "", "學長已介紹專業攝影"),
    (4, "攝影與宣傳", "發新聞稿", "校友會與 EMBA 辦公室發稿", "Yvonne", "Jill", "祕書長暫排", "", "賽後發稿"),
    (21, "教練與成績", "教練當天分工", "熱身、帶跑、收操", "", "星星", "祕書長暫排", "", "確認教練分工"),
    (20, "教練與成績", "成績與分隊公告", "當天公布成績，之後公布分隊", "", "星星", "已認領", "", "星星學長公布"),
]

# ---------- 當天配置（試算表 12/21 晚） ----------
# (項次, 準備項目, 現場任務, 時段, 地點, 工作人員, 狀態, 還缺幾位, 備註)
ONSITE = [
    (18, "報名表單及收錢", "現場補收費", "05:30 報到", "報到桌", "Jessie", "待認領", "", ""),
    (9, "海選衣服", "發衣服（同第 16 項）", "05:30 報到", "報到桌", "Sam", "待認領", "", "Vinka 當天不在"),
    (25, "號碼布加晶片", "發號碼布（同第 16 項）", "05:30 報到", "報到桌", "Sam", "待認領", "", ""),
    (16, "報到、發衣服人員", "報到桌", "05:30 報到", "報到桌", "Grace", "待認領", "", ""),
    (16, "報到、發衣服人員", "發衣服與號碼布", "05:30 報到", "報到桌", "Sam", "待認領", "", ""),
    (16, "報到、發衣服人員", "收費", "05:30 報到", "報到桌", "Jessie", "待認領", "", ""),
    (17, "場地", "場地總管", "全程", "起點", "星星", "待認領", "", ""),
    (2, "鳴槍的道具", "交給致詞的長官鳴槍", "06:15 起跑", "起點", "星星", "待認領", "", ""),
    (10, "計時廠商", "計時與眾點資訊對口", "全程", "起點", "星星", "待認領", "", ""),
    (24, "帳篷及桌椅", "搭與收帳篷、桌椅", "05:30 報到", "起點", "", "待認領", "", ""),
    (21, "教練當天分工", "熱身、收操", "06:00 熱身", "起點", "", "待認領", "", ""),
    (13, "騎腳踏車", "前導與機動腳踏車", "06:15 起跑", "賽道", "", "待認領", "3", "學長姊"),
    (15, "配速氣球", "帶一組配速（5、6、7 分速各一組）", "06:15 起跑", "賽道", "Grace", "待認領", "", "B 組由 Grace 帶，Vinka 當天不在"),
    (15, "配速氣球", "帶一組配速（5、6、7 分速各一組）", "06:15 起跑", "賽道", "Sandy", "待認領", "", ""),
    (15, "配速氣球", "帶一組配速（5、6、7 分速各一組）", "06:15 起跑", "賽道", "David", "待認領", "", ""),
    (15, "配速氣球", "配速員", "06:15 起跑", "賽道", "Jessie", "待認領", "", ""),
    (15, "配速氣球", "其他配速員", "06:15 起跑", "賽道", "", "待認領", "", ""),
    (3, "攝影", "起跑、折返、終點攝影", "全程", "賽道", "牛浩軒", "已認領", "", ""),
    (14, "醫藥箱", "折返點箱", "折返點", "折返點", "", "待認領", "", "交第 12 項折返點人員"),
    (11, "折返點（橡皮圈）", "發折返信物", "折返點", "折返點", "", "待認領", "", "由第 12 項折返點人員做"),
    (12, "折返點工作人員", "折返點發信物、計時", "折返點", "折返點", "", "待認領", "2", "學長姊"),
    (6, "補給人員", "補給站", "全程", "補給站", "Melody", "待認領", "", ""),
    (6, "補給人員", "補給站", "全程", "補給站", "", "待認領", "2", "學長姊"),
    (7, "補給品", "補給品到場、擺站", "05:30 報到", "補給站", "豆爸、豆媽", "待認領", "", ""),
    (1, "AED 工作人員", "急救證照人員", "全程", "終點", "", "待認領", "2", ""),
    (14, "醫藥箱", "終點箱", "全程", "終點", "Sandy", "待認領", "", ""),
    (8, "早餐", "海選後的早餐", "08:00 終點", "終點", "豆爸、豆媽", "待認領", "", ""),
    (20, "成績與分隊公告", "成績", "08:00 終點", "終點", "星星", "待認領", "", ""),
    (20, "成績與分隊公告", "公告", "08:30 說明", "終點", "", "待認領", "", ""),
]

# ---------- 當天分組（祕書長 2026-12-26：7 組各有組長；抄自 09_海選當天流程/dayplan.py 的 GROUPS，急救兩位不寫姓名） ----------
# (編號, 組名, 做什麼, 組長, 其他組員, 備註)
GROUPS = [
    (1, "報到服務組", "對名冊、發衣服與裝備、現場收費、加購品", "Grace", ["Melody", "Amy", "Rebecca"], "人數暫定 5 人，現有 4 位；組內分工由組長決定"),
    (2, "場地器材組", "搭收帳篷、擺收桌子", "George 王禮聲", ["BC", "Roger", "江渝"], "怎麼組裝、人員怎麼分配由組長決定"),
    (3, "賽道計時組", "折返點發手環、終點記錄跑回來的次序、計時廠商對口", "星星", ["阿牛", "Allison"], "折返點還缺 1 位；星星跑步中去領跑，終點記次序還缺 1 位"),
    (4, "補給組", "補給站、搬運早餐、完賽補水與早餐", "豆爸", ["豆媽 吳嘉惠", "Sam"], "Sam 負責搬運早餐"),
    (5, "醫療安全組", "醫療站、AED、急救", "Michelle", ["兩位急救證照朋友"], ""),
    (6, "典禮紀錄組", "主持、致詞與接待長官、攝影", "Sandy", ["Alfred"], "Sandy 當主持人；攝影待確認"),
    (7, "領跑組", "鳴槍、領跑、配速", "Jessie", ["星星"], "星星同時是賽道計時組組長；前導腳踏車還缺 1 位"),
]
GROUPS_DATE = "2026-12-26"
# 場地器材清點（祕書長 2026-12-27；抄自 dayplan.py 的 EQUIP）：(器材, 需要, 已有, 說明)
EQUIP_DATE = "2026-12-27"
EQUIP = [("大帳", 3, 3, "3×3 兩頂：一頂在學校、一頂 KK 學長帶來；4×4 一頂：Michelle 協助"), ("小帳", 1, 1, ""), ("桌子", 5, 2, ""), ("椅子", 8, 8, ""), ("鳴槍道具", 8, 8, "豆爸已找到")]


def build_equip():
    head = "<th></th><th>器材</th><th>需要</th><th>已有</th><th>還缺</th><th>說明</th>"
    rows = []
    for i, (a, n, h, note) in enumerate(EQUIP, 1):
        lack = f'<span>缺 {n - h}</span>' if n > h else '<span class="hw-ok">夠</span>'
        rows.append(f' <tr><td class="hw-n">{i}</td><td class="hw-it">{esc(a)}</td><td class="hw-pre">需要 {n}</td><td class="hw-pre">已有 {h}</td>'
                    f'<td class="hw-o22">{lack}</td><td class="hw-nt">{esc(note)}</td></tr>')
    return ('<div class="hw-grp hw-eq">\n <div class="hw-gh"><span class="hw-ic"><svg viewBox="0 0 24 24">' + ICON["起點"] + '</svg></span>'
            f'<b>場地器材</b><em><i>{len(EQUIP)} 項</i>{EQUIP_DATE} 清點</em></div>\n'
            f' <table><thead><tr>{head}</tr></thead><tbody>\n' + "\n".join(rows) + '\n </tbody></table>\n</div>')
# 各組顏色（深、淺），同 dayplan.py 的 GROUP_COLORS
GROUP_COLORS = {1: ("F6C99B", "FDF0E1"), 2: ("C5DBA4", "F0F5E6"), 3: ("B3D0EE", "EAF2FA"), 4: ("A9DAD1", "E6F4F1"),
                5: ("F1B5AF", "FBE9E7"), 6: ("CFBCE6", "F1EAF7"), 7: ("D6CBB8", "F3EFE8")}


def build_groups():
    head = "<th></th><th>組別</th><th>做什麼</th><th>組長</th><th>組員</th><th>備註</th>"
    rows = []
    for n, name, what, lead, mem, note in GROUPS:
        m = "".join(f'<span class="hw-tbc">{esc(x)}</span>' for x in mem)
        dk, lt = GROUP_COLORS[n]
        rows.append(f' <tr style="background:#{lt}"><td class="hw-n">{n}</td><td class="hw-it"><b class="hw-gn" style="background:#{dk}">{esc(name)}</b></td><td class="hw-pre">{esc(what)}</td>'
                    f'<td class="hw-o22"><span class="hw-ok">{esc(lead)}</span></td><td class="hw-o23">{m}</td><td class="hw-nt">{esc(note)}</td></tr>')
    return ('<div class="hw-grp hw-team">\n <div class="hw-gh"><span class="hw-ic"><svg viewBox="0 0 24 24">' + ICON["起點"] + '</svg></span>'
            f'<b>當天分 {len(GROUPS)} 組</b><em><i>{len(GROUPS)} 組</i>每組一位組長，祕書長做總控</em></div>\n'
            f' <table><thead><tr>{head}</tr></thead><tbody>\n' + "\n".join(rows) + '\n </tbody></table>\n</div>')


ICON = {
    "報名與海選衣服": '<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 4V3h6v1"/><path d="M9 10h6M9 14h6M9 18h3"/>',
    "醫療與安全": '<path d="M12 21s-7-4.6-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 11c0 5.4-7 10-7 10z"/><path d="M8 12h2l1-2 2 4 1-2h2"/>',
    "起跑與賽道": '<path d="M5 21V4"/><path d="M5 4h12l-2 4 2 4H5"/>',
    "報到、補給與早餐": '<path d="M8 3h8l-1 6a3 3 0 0 1-6 0z"/><path d="M12 12v6M8 21h8"/>',
    "攝影與宣傳": '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8 7l2-3h4l2 3"/><circle cx="12" cy="13.5" r="3.5"/>',
    "教練與成績": '<circle cx="12" cy="13" r="8"/><path d="M12 9v4l3 2M9 2h6"/>',
    "報到桌": '<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 4V3h6v1"/><path d="M9 10h6M9 14h6M9 18h3"/>',
    "起點": '<path d="M5 21V4"/><path d="M5 4h12l-2 4 2 4H5"/>',
    "賽道": '<circle cx="6" cy="17" r="3"/><circle cx="18" cy="17" r="3"/><path d="M6 17l4-8h5l3 8M10 9l-2-3h3"/>',
    "折返點": '<path d="M7 20V9a4 4 0 0 1 4-4h2a4 4 0 0 1 4 4v3"/><path d="M14 9l3 3 3-3"/>',
    "補給站": '<path d="M9 3h6v3l1 2v11a2 2 0 0 1-2 2h-4a2 2 0 0 1-2-2V8l1-2z"/><path d="M8 13h8"/>',
    "終點": '<circle cx="12" cy="13" r="8"/><path d="M12 9v4l3 2M9 2h6"/>',
}
OWNER = {"報名與海選衣服": "財務組、裝備組負責", "醫療與安全": "醫療組 王慕梅（Michelle）負責", "起跑與賽道": "訓練長 星星負責",
         "報到、補給與早餐": "行政 Grace、活動 豆爸豆媽負責", "攝影與宣傳": "活動組負責", "教練與成績": "訓練長 星星、祕書長負責"}
SITE_SUB = {"報到桌": "05:30 報到開始", "起點": "06:00 熱身、06:15 起跑", "賽道": "起跑後到終點", "折返點": "6 公里處", "補給站": "賽道中段", "終點": "08:00 起"}


def esc(t):
    return html.escape(str(t), quote=False)


def chip(name, status, need=""):
    name = name.strip()
    if name and status == "已認領":
        return f'<span class="hw-ok">{esc(name)}</span>'
    if name:
        return f'<span class="hw-tbc">{esc(name)}</span>'
    n = f"{need} 位" if need else ""
    return f'<span>{("待認領 " + n).strip()}</span>'


def group_html(title, sub, rows_html, head, icon):
    return (f'<div class="hw-grp">\n <div class="hw-gh"><span class="hw-ic"><svg viewBox="0 0 24 24">{icon}</svg></span>'
            f'<b>{esc(title)}</b><em><i>{len(rows_html)} 項</i>{esc(sub)}</em></div>\n'
            f' <table><thead><tr>{head}</tr></thead><tbody>\n' + "\n".join(rows_html) + '\n </tbody></table>\n</div>')


def build_prep():
    order = ["報名與海選衣服", "醫療與安全", "起跑與賽道", "報到、補給與早餐", "攝影與宣傳", "教練與成績"]
    head = "<th></th><th>準備項目</th><th>要做什麼</th><th>戈21 做法（參考）</th><th>負責的人</th><th>期限與備註</th>"
    out = []
    for g in order:
        rows = []
        for n, grp, item, what, g21, who, st, due, note in PREP:
            if grp != g:
                continue
            tag = ' <span class="hw-new">戈22 新增</span>' if note == "戈22 新增" else ""
            note2 = "" if note == "戈22 新增" else note
            extra = "<br>".join(x for x in [("期限 " + due) if due else "", note2] if x)
            rows.append(f' <tr><td class="hw-n">{n}</td><td class="hw-it">{esc(item)}{tag}</td><td class="hw-pre">{esc(what)}</td>'
                        f'<td class="hw-o21">{esc(g21)}</td><td class="hw-o22">{chip(who, st)}</td><td class="hw-nt">{esc(extra).replace("&lt;br&gt;", "<br>")}</td></tr>')
        out.append(group_html(g, OWNER[g], rows, head, ICON[g]))
    return "\n\n".join(out)


def build_onsite():
    order = ["報到桌", "起點", "賽道", "折返點", "補給站", "終點"]
    head = "<th></th><th>項目</th><th>現場任務</th><th>時段</th><th>負責的人</th><th>備註</th>"
    out = []
    for g in order:
        rows = []
        for n, item, task, tm, site, who, st, need, note in ONSITE:
            if site != g:
                continue
            rows.append(f' <tr><td class="hw-n">{n}</td><td class="hw-it">{esc(item)}</td><td class="hw-pre">{esc(task)}</td>'
                        f'<td class="hw-tm">{esc(tm)}</td><td class="hw-o23">{chip(who, st, need)}</td><td class="hw-nt">{esc(note)}</td></tr>')
        out.append(group_html(g, SITE_SUB[g], rows, head, ICON[g]))
    return "\n\n".join(out)


need_total = sum(int(r[7]) for r in ONSITE if r[7])
open_slots = sum(1 for r in ONSITE if not r[5].strip())

NEW = f'''<h3 class="vh hw-top">海選的工作分配<small>依共同編輯表，分前期準備與當天配置</small></h3>
<div class="hw-sum">
 <div><b>{len(PREP)}</b><span>項前期準備</span></div>
 <div><b>{len(ONSITE)}</b><span>個當天位子</span></div>
 <div class="hw-need"><b>{open_slots}</b><span>個位子還沒有人</span></div>
</div>

<h3 class="mh hw-h">海選當天分組<small class="hw-hs">{GROUPS_DATE} 定：當天工作人員分 {len(GROUPS)} 組，組內怎麼分工由組長決定；當天的人以這張為準</small></h3>

{build_groups()}

{build_equip()}

<h3 class="mh hw-h">一、前期準備<small class="hw-hs">賽前把東西備好的人，照分區</small></h3>

{build_prep()}

<h3 class="mh hw-h">二、當天配置<small class="hw-hs">海選當天的現場位子，照地點（12/21 的舊版，還沒照分組更新）</small></h3>

{build_onsite()}

<p class="hw-src">兩段都照學長姊共同編輯的試算表整理，項次沿用戈21 海選「前置工作與人員安排」的編號（17、18、20、21 是戈22 新增，24、25 是從第 10 項拆出來的帳篷與號碼布）。綠色是本人已認領，藍色是祕書長先排的人選、還沒跟本人確認，紅色虛線是還沒有人。當天還缺的人手：急救證照 2 位、折返點 2 位、前導腳踏車 3 位、補給站 2 位、配速員與搭收帳篷，請學長姊在試算表或 LINE 群認領。更新日 {DATE}</p>'''

s = IDX.read_text(encoding="utf-8")
m = re.search(r'<h3 class="vh hw-top">.*?<p class="hw-src">.*?</p>', s, re.S)
assert m, "hxwork block not found"
s = s[:m.start()] + NEW + s[m.end():]

# CSS：新欄位與小標
if ".hw-hs{" not in s:
    s = s.replace(".hw-src{margin-top:18px;color:var(--mute);font-size:14px}",
                  ".hw-src{margin-top:18px;color:var(--mute);font-size:14px}\n"
                  ".hw-h small.hw-hs{display:block;font-size:14px;font-weight:400;color:var(--mute);margin-top:2px}\n"
                  ".hw-grp td.hw-tm{width:11%;white-space:nowrap;color:var(--sub)}\n"
                  ".hw-grp td.hw-nt{width:20%;color:var(--sub);font-size:14.5px}")
    s = s.replace(' .hw-grp td.hw-o23:before{content:"現場 ";color:var(--mute);font-size:14px}\n}',
                  ' .hw-grp td.hw-o23:before{content:"現場 ";color:var(--mute);font-size:14px}\n'
                  ' .hw-grp td.hw-tm:before{content:"時段：";color:var(--mute)}\n'
                  ' .hw-grp td.hw-nt:empty{display:none}\n'
                  ' .hw-grp td.hw-nt{margin-top:4px}\n}')
    s = s.replace(' .hw-grp td.hw-o22:before{content:"準備 ";color:var(--mute);font-size:14px}',
                  ' .hw-grp td.hw-o22:before{content:"負責 ";color:var(--mute);font-size:14px}')

if ".hw-eq td.hw-o22:before" not in s:
    s = s.replace(' .hw-grp td.hw-tm:before{content:"時段：";color:var(--mute)}', ' .hw-grp td.hw-tm:before{content:"時段：";color:var(--mute)}\n .hw-eq td.hw-o22:before{content:"還缺 "}', 1)
if ".hw-gn{" not in s:
    s = s.replace(".hw-h small.hw-hs{", ".hw-gn{display:inline-block;border-radius:6px;padding:2px 10px;color:#2B1F14}\n.hw-h small.hw-hs{", 1)
if ".hw-team td.hw-o22:before" not in s:
    s = s.replace(".hw-h small.hw-hs{", ".hw-team td.hw-o23 span{margin:0 4px 3px 0}\n.hw-h small.hw-hs{", 1)
    s = s.replace(' .hw-grp td.hw-tm:before{content:"時段：";color:var(--mute)}', ' .hw-grp td.hw-tm:before{content:"時段：";color:var(--mute)}\n .hw-team td.hw-o22:before{content:"組長 "}\n .hw-team td.hw-o23:before{content:"組員 "}', 1)

# 海選頁尾日期
s = re.sub(r'(<section class="slide" id="hxwork" data-g="hxwork">.*?<div class="foot"><span>政大 EMBA 戈22 ｜ )\d{4}-\d{2}-\d{2}', lambda mm: mm.group(1) + DATE, s, count=1, flags=re.S)
IDX.write_text(s, encoding="utf-8")
print("ok", len(PREP), "prep", len(ONSITE), "onsite", "open", open_slots, "need", need_total)
