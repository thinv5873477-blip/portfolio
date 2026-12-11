import json

# ==========================================
# 1. 第一軸：12 大勢力陣營與斷點設定（含詳細數值敘述）
# ==========================================
FACTIONS = {
    "冒險家": {
        "breakpoints": [2, 4, 6, 8, 10],
        "desc": "楓葉祝福：僅強化冒險家，提供雙攻與雙防加成；10人觸發全圖聯盟齊射。",
        "tier_effects": {
            2: "冒險家獲得 +12% 物攻/法強、+15 雙防",
            4: "冒險家獲得 +25% 物攻/法強、+30 雙防",
            6: "冒險家獲得 +45% 物攻/法強、+50 雙防",
            8: "冒險家獲得 +75% 物攻/法強、+80 雙防",
            10: "觸發全圖楓葉齊射，每秒對全體敵人造成 120 真實傷害",
        },
    },
    "皇家騎士團": {
        "breakpoints": [2, 4, 6],
        "desc": "女皇的祝福：賦予全隊雙防、控制抗性，並在受擊時觸發聖盾反擊。",
        "tier_effects": {
            2: "+25 雙防與 20% 減傷反彈",
            4: "+55 雙防、35% 控制抗性與聖盾反擊",
            6: "+100 雙防、免疫控制並每 3 秒治療 12% 最大生命",
        },
    },
    "英雄團": {
        "breakpoints": [1, 2, 3, 4, 5, 6],
        "desc": "普力特的祝福：依場上不同英雄團人數疊加最多 6 層全屬性增益。",
        "tier_effects": {
            1: "全隊 +8% 攻速與 +8% 技能傷害",
            2: "全隊 +15% 攻速、+15% 技能傷害",
            3: "全隊 +22% 攻速、+22% 技能傷害、+150 生命",
            4: "全隊 +32% 攻速、+32% 技能傷害、+300 生命",
            5: "全隊 +45% 攻速、+45% 技能傷害、+500 生命",
            6: "普力特終極祝福：全屬性翻倍且開戰立即滿魔力",
        },
    },
    "末日反抗軍": {
        "breakpoints": [2, 4],
        "desc": "埃德爾斯坦科技：開戰強化裝備屬性，陣亡時引爆能量對周圍造成傷害。",
        "tier_effects": {
            2: "反抗軍獲得 +20% 攻速，陣亡時自爆造成 250 魔法傷害",
            4: "反抗軍獲得 +45% 攻速，陣亡時自爆造成 600 範圍真實傷害",
        },
    },
    "惡魔": {
        "breakpoints": [2],
        "desc": "魔族精氣血契：雙人啟動，捨棄藍條改以生命換取高爆發真實傷害。",
        "tier_effects": {
            2: "惡魔單位依已損失生命獲得最高 +60% 攻速與 35% 額外真實傷害",
        },
    },
    "超新星": {
        "breakpoints": [2, 4],
        "desc": "龍族魔力覺醒：蓄滿龍族能量後變身強化，並釋放全場衝擊波。",
        "tier_effects": {
            2: "施法 2 次後覺醒：+25% 傷害與 220 範圍衝擊波",
            4: "施法 1 次即覺醒：+55% 傷害、+30% 吸血與 450 衝擊波",
        },
    },
    "雷普族": {
        "breakpoints": [2, 4],
        "desc": "乙太魔力矩陣：在棋盤生成結晶格，施法充能後觸發全場乙太共鳴。",
        "tier_effects": {
            2: "友軍施法時為雷普族回復 10 魔力並附加 +15% 魔傷",
            4: "每 4 次全隊施法觸發乙太共鳴，對敵全體造成 380 魔法傷害",
        },
    },
    "阿尼瑪": {
        "breakpoints": [1, 3],
        "desc": "天地人龍脈共鳴：施法觸發三才道術，3人時全隊連鎖增傷與回復。",
        "tier_effects": {
            1: "阿尼瑪單位施法後額外造成 120 道術傷害",
            3: "全隊獲得 +25% 技能傷害且每次施法回復 120 生命",
        },
    },
    "曉之陣": {
        "breakpoints": [1, 2],
        "desc": "花狐與櫻花結界：展開領域降低敵軍攻速與回魔效率。",
        "tier_effects": {
            1: "降低敵方全體 15% 攻速",
            2: "降低敵方全體 30% 攻速與 25% 魔力回復",
        },
    },
    "江湖": {
        "breakpoints": [1, 2],
        "desc": "武林靈犀契約：墨玄與琳恩建立真氣連線，分攤傷害並大幅增傷。",
        "tier_effects": {
            1: "江湖單位獲得 +18% 全能吸血",
            2: "真氣連線：分攤 30% 所受傷害並獲得 +35% 傷害增幅",
        },
    },
    "朋友世界": {
        "breakpoints": [1],
        "desc": "念動力掌控：凱內西斯開戰以念力抓取敵方前排砸向後排造成暈眩。",
        "tier_effects": {
            1: "開戰瞬間對敵方隨機 2 名單位造成 220 傷害與 1.5 秒暈眩",
        },
    },
    "超越者": {
        "breakpoints": [1],
        "desc": "時間雙子切換：神之子在阿爾法/貝塔間切換並短暫凍結全場敵人時間。",
        "tier_effects": {
            1: "神之子首次施法時凍結全場敵人 1.5 秒並回復自身 25% 生命",
        },
    },
}

# ==========================================
# 2. 第二軸：13 大標準戰棋職業與斷點設定（含詳細數值敘述）
# ==========================================
CLASSES = {
    "護衛": {
        "breakpoints": [2, 3],
        "desc": "高額雙防強化，開戰前 10 秒雙防翻倍，穩固前排防線。",
        "tier_effects": {
            2: "護衛獲得 +40 物防/魔防（前 10 秒翻倍至 +80）",
            3: "全隊獲得 +35 雙防，護衛獲得 +90 雙防（前 10 秒翻倍）",
        },
    },
    "先鋒": {
        "breakpoints": [2, 4],
        "desc": "開戰獲得最大生命百分比護盾，護盾存在期間大幅減傷。",
        "tier_effects": {
            2: "開戰獲得 25% 最大生命護盾與 15% 護盾減傷",
            4: "開戰獲得 50% 最大生命護盾與 30% 護盾減傷",
        },
    },
    "鬥士": {
        "breakpoints": [2, 4],
        "desc": "提升全隊最大生命值，鬥士自身獲得雙倍生命加成。",
        "tier_effects": {
            2: "全隊 +150 最大生命（鬥士 +300）",
            4: "全隊 +350 最大生命（鬥士 +700）",
        },
    },
    "殺戮者": {
        "breakpoints": [2, 4],
        "desc": "獲得全能吸血效果，並對生命低於 50% 的敵人造成額外處決傷害。",
        "tier_effects": {
            2: "+15% 全能吸血，對半血以下敵人 +25% 傷害",
            4: "+30% 全能吸血，對半血以下敵人 +55% 傷害",
        },
    },
    "決鬥者": {
        "breakpoints": [2, 4, 6],
        "desc": "每次普攻疊加攻擊速度（最高疊加 12 層），越打越快。",
        "tier_effects": {
            2: "每次普攻 +6% 攻速（最高 +72%）",
            4: "每次普攻 +12% 攻速（最高 +144%）",
            6: "每次普攻 +20% 攻速（最高 +240%）並附帶 15% 閃避",
        },
    },
    "刺客": {
        "breakpoints": [2, 4, 6],
        "desc": "開戰躍入敵方後排切入輸出，且技能傷害可以觸發暴擊。",
        "tier_effects": {
            2: "+20% 暴擊率與 +25% 暴擊傷害，技能可暴擊",
            4: "+40% 暴擊率與 +50% 暴擊傷害，技能可暴擊",
            6: "+65% 暴擊率與 +90% 暴擊傷害，開戰首次普攻必暴擊",
        },
    },
    "射手": {
        "breakpoints": [2, 4],
        "desc": "提供額外攻速與物理攻擊，普攻可削弱目標物理防禦。",
        "tier_effects": {
            2: "射手 +20% 物攻與 +15% 攻速，普攻削弱目標 20% 物防",
            4: "射手 +45% 物攻與 +35% 攻速，普攻削弱目標 40% 物防",
        },
    },
    "狙擊手": {
        "breakpoints": [2, 4],
        "desc": "攻擊距離 +2 格，距離目標越遠造成的傷害越高。",
        "tier_effects": {
            2: "射程 +2 格，每相距 1 格 +10% 傷害",
            4: "射程 +2 格，每相距 1 格 +22% 傷害且無視 30% 物防",
        },
    },
    "砲手": {
        "breakpoints": [2, 3],
        "desc": "每第 4 次普攻發射範圍爆裂砲擊，造成群體物理傷害。",
        "tier_effects": {
            2: "第 4 次普攻造成 160% 攻擊力的範圍爆炸傷害",
            3: "第 4 次普攻造成 260% 攻擊力的範圍爆炸傷害並擊退",
        },
    },
    "法師": {
        "breakpoints": [2, 4, 6],
        "desc": "提升全隊法術強度，法師獲得雙倍法強並有機率雙重施法。",
        "tier_effects": {
            2: "全隊 +15% 技能傷害（法師 +30%）",
            4: "全隊 +35% 技能傷害（法師 +70%），法師 30% 機率雙重施法",
            6: "全隊 +60% 技能傷害（法師 +120%），法師 65% 機率雙重施法",
        },
    },
    "學者": {
        "breakpoints": [2, 4],
        "desc": "全體友軍每 2 秒額外回復魔力，加速大招施放頻率。",
        "tier_effects": {
            2: "全隊每 2 秒回復 +12 魔力",
            4: "全隊每 2 秒回復 +26 魔力，學者額外回復 +10 魔力",
        },
    },
    "召喚師": {
        "breakpoints": [2, 4],
        "desc": "施放技能時額外生成獨立召喚物協同作戰並分擔火力。",
        "tier_effects": {
            2: "召喚物獲得 +35% 生命與攻擊力",
            4: "召喚物獲得 +80% 生命與攻擊力，且同時可存在 2 隻",
        },
    },
    "靈能使": {
        "breakpoints": [2, 4],
        "desc": "全隊增加魔法防禦，並全面提升治療與護盾效能。",
        "tier_effects": {
            2: "全隊 +25 魔防，治療與護盾效能 +20%",
            4: "全隊 +60 魔防，治療與護盾效能 +45%",
        },
    },
}

STAR_MULTIPLIERS = {
    "hp": [1.0, 1.8, 3.2, 6.0],
    "atk": [1.0, 1.65, 2.7, 4.8],
}

# ==========================================
# 3. 角色卡池資料庫（完整 51 隻《新楓之谷》角色＋技能詳細敘述＋1~4星技能%）
# ==========================================
CHAMPIONS = [
    # --- 冒險家 (15) ---
    {"id": "fire_poison", "name": "火毒", "cost": 1, "faction": "冒險家", "classes": ["法師"], "hp": 520, "atk": 40, "mana": 50, "skill": "劇毒領域", "skill_pcts": [1.20, 1.80, 2.70, 3.35], "skill_desc": "在目標腳下召喚劇毒火海，造成高額魔法傷害並使敵人持續灼燒扣血。"},
    {"id": "buccaneer", "name": "拳霸", "cost": 1, "faction": "冒險家", "classes": ["鬥士"], "hp": 680, "atk": 52, "mana": 60, "skill": "閃連殺", "skill_pcts": [1.35, 2.00, 2.80, 3.40], "skill_desc": "以超高速連環重拳轟擊面前敵人，造成物理傷害並回復自身 12% 生命。"},
    {"id": "paladin", "name": "聖騎士", "cost": 2, "faction": "冒險家", "classes": ["護衛"], "hp": 820, "atk": 48, "mana": 70, "skill": "神聖衝擊", "skill_pcts": [1.45, 2.05, 2.80, 3.35], "skill_desc": "舉起聖盾重擊目標造成傷害、暈眩 1.2 秒並獲得 220 點護盾。"},
    {"id": "bowmaster", "name": "箭神", "cost": 2, "faction": "冒險家", "classes": ["射手"], "hp": 560, "atk": 60, "mana": 55, "skill": "暴風神射", "skill_pcts": [1.60, 2.25, 3.00, 3.45], "skill_desc": "朝目標傾瀉高速箭矢，連續射擊 4 次造成物理傷害。"},
    {"id": "marksman", "name": "神射手", "cost": 2, "faction": "冒險家", "classes": ["狙擊手"], "hp": 550, "atk": 64, "mana": 65, "skill": "光速神弩", "skill_pcts": [1.75, 2.45, 3.20, 3.60], "skill_desc": "蓄力射出貫穿長箭，對最遠目標造成必中暴擊物理傷害。"},
    {"id": "shadower", "name": "暗影神偷", "cost": 2, "faction": "冒險家", "classes": ["刺客"], "hp": 610, "atk": 62, "mana": 50, "skill": "暗殺", "skill_pcts": [1.70, 2.40, 3.15, 3.55], "skill_desc": "潛行至目標身後發動致命背刺，造成傷害並附加破防效果。"},
    {"id": "bishop", "name": "主教", "cost": 3, "faction": "冒險家", "classes": ["學者"], "hp": 680, "atk": 45, "mana": 80, "skill": "聖靈祈禱", "skill_pcts": [1.50, 2.30, 3.00, 3.60], "skill_desc": "展開神聖祈禱領域，為血量最低的 3 名友軍回復生命並提升 20% 攻速。"},
    {"id": "cannoneer", "name": "重砲指揮官", "cost": 3, "faction": "冒險家", "classes": ["砲手"], "hp": 700, "atk": 68, "mana": 75, "skill": "加農砲連擊", "skill_pcts": [1.80, 2.50, 3.25, 3.85], "skill_desc": "發射巨型加農砲彈轟炸敵陣，對範圍內敵人造成物理傷害與擊退。"},
    {"id": "dark_knight", "name": "黑騎士", "cost": 4, "faction": "冒險家", "classes": ["先鋒"], "hp": 1020, "atk": 72, "mana": 70, "skill": "轉生契約", "skill_pcts": [1.90, 2.70, 5.80, 16.00], "skill_desc": "橫掃長槍造成範圍傷害，並獲得持續 4 秒的 350 護盾與吸血強化。"},
    {"id": "hero", "name": "英雄", "cost": 4, "faction": "冒險家", "classes": ["殺戮者"], "hp": 960, "atk": 84, "mana": 60, "skill": "鬥氣爆發", "skill_pcts": [2.35, 2.95, 8.80, 19.00], "skill_desc": "解放鬥氣劍壓劈斬敵人，造成高額傷害（對半血以下目標再增傷 35%）。"},
    {"id": "ice_lightning", "name": "冰雷", "cost": 4, "faction": "冒險家", "classes": ["法師"], "hp": 720, "atk": 58, "mana": 65, "skill": "冰雪咆哮", "skill_pcts": [2.10, 2.80, 7.20, 17.50], "skill_desc": "召喚極寒暴雪轟擊多數敵軍，造成魔法傷害並降低敵方攻速 30%。"},
    {"id": "night_lord", "name": "夜使者", "cost": 4, "faction": "冒險家", "classes": ["刺客"], "hp": 720, "atk": 95, "mana": 50, "skill": "散式投擲", "skill_pcts": [2.45, 3.00, 9.50, 20.00], "skill_desc": "同時擲出多枚四飛閃標記，對目標與鄰近敵人造成暴擊物理傷害。"},
    {"id": "corsair", "name": "槍神", "cost": 4, "faction": "冒險家", "classes": ["砲手"], "hp": 740, "atk": 86, "mana": 65, "skill": "諾特勒斯號", "skill_pcts": [2.25, 2.90, 8.20, 18.50], "skill_desc": "呼叫戰艦進行全場砲擊支援，對大範圍敵軍造成爆炸傷害。"},
    {"id": "pathfinder", "name": "開拓者", "cost": 5, "faction": "冒險家", "classes": ["狙擊手", "法師"], "hp": 850, "atk": 90, "mana": 70, "skill": "遺跡解放", "skill_pcts": [2.75, 3.80, 12.00, 999.99], "skill_desc": "解放古代遺跡魔力射出追蹤魔箭，造成混合傷害並附帶詛咒印記。", "skill_4star_name": "終極遺跡風暴", "skill_4star_desc": "【4★質變】魔箭貫穿全場所有敵人，引爆連鎖遺跡黑洞造成 99999% 全圖毀滅傷害！"},
    {"id": "dual_blade", "name": "影武者", "cost": 5, "faction": "冒險家", "classes": ["刺客", "殺戮者"], "hp": 880, "atk": 98, "mana": 55, "skill": "修羅", "skill_pcts": [2.95, 4.40, 14.50, 999.99], "skill_desc": "化作殘影進行 6 段狂暴雙刀亂舞，無視 40% 物防並造成致命傷害。", "skill_4star_name": "修羅・全圖影斬", "skill_4star_desc": "【4★質變】化作無敵暗影分身同時瞬斬全場敵軍 6 次，造成 99999% 全圖致命傷害！"},

    # --- 皇家騎士團 (6) ---
    {"id": "soul_master", "name": "聖魂劍士", "cost": 1, "faction": "皇家騎士團", "classes": ["決鬥者"], "hp": 650, "atk": 55, "mana": 60, "skill": "宇宙爆裂", "skill_pcts": [1.30, 1.95, 2.75, 3.35], "skill_desc": "斬出日月星辰劍氣，對前方敵人造成傷害並獲得短暫減傷。"},
    {"id": "mihile", "name": "米哈逸", "cost": 2, "faction": "皇家騎士團", "classes": ["護衛"], "hp": 800, "atk": 45, "mana": 70, "skill": "光之守護", "skill_pcts": [1.40, 2.00, 2.75, 3.30], "skill_desc": "展開皇家光盾保護自己與周圍友軍，獲得 300 護盾並反彈敵方傷害。"},
    {"id": "thunder_breaker", "name": "閃雷悍將", "cost": 2, "faction": "皇家騎士團", "classes": ["決鬥者"], "hp": 710, "atk": 62, "mana": 55, "skill": "殲滅閃電", "skill_pcts": [1.55, 2.20, 2.95, 3.45], "skill_desc": "喚醒雷電與海浪重拳連打，造成傷害並額外提升自身 25% 攻速。"},
    {"id": "flame_wizard", "name": "烈焰巫師", "cost": 3, "faction": "皇家騎士團", "classes": ["法師"], "hp": 640, "atk": 54, "mana": 65, "skill": "炙熱元素", "skill_pcts": [1.85, 2.55, 3.30, 3.90], "skill_desc": "召喚巨大炎陽火球貫穿敵陣，對路徑上所有敵人造成魔法傷害。"},
    {"id": "wind_archer", "name": "破風使者", "cost": 3, "faction": "皇家騎士團", "classes": ["射手"], "hp": 660, "atk": 70, "mana": 60, "skill": "天空之歌", "skill_pcts": [1.75, 2.45, 3.20, 3.80], "skill_desc": "吹奏風之精靈曲調射出翡翠箭雨，造成傷害並擊退近身敵人。"},
    {"id": "night_walker", "name": "暗夜行者", "cost": 3, "faction": "皇家騎士團", "classes": ["刺客"], "hp": 670, "atk": 76, "mana": 55, "skill": "五連投擲", "skill_pcts": [1.90, 2.60, 3.35, 3.95], "skill_desc": "召喚暗影蝙蝠與五連飛鏢突襲敵方後排，造成傷害與中毒效果。"},

    # --- 英雄團 (6) ---
    {"id": "evan", "name": "龍魔導士", "cost": 1, "faction": "英雄團", "classes": ["學者"], "hp": 540, "atk": 44, "mana": 60, "skill": "龍之氣息", "skill_pcts": [1.25, 1.90, 2.70, 3.30], "skill_desc": "與寶貝龍合力噴吐龍炎，對目標造成魔法傷害。"},
    {"id": "aran", "name": "狂狼勇士", "cost": 3, "faction": "英雄團", "classes": ["殺戮者"], "hp": 850, "atk": 75, "mana": 60, "skill": "比耀德", "skill_pcts": [1.85, 2.55, 3.30, 3.90], "skill_desc": "揮舞瑪哈長矛連斬三段，造成物理傷害並回復自身 20% 已損失生命。"},
    {"id": "mercedes", "name": "精靈遊俠", "cost": 3, "faction": "英雄團", "classes": ["射手"], "hp": 650, "atk": 72, "mana": 60, "skill": "伊修塔爾之環", "skill_pcts": [1.80, 2.50, 3.25, 3.85], "skill_desc": "以極快雙弩連射形成光環箭矢，造成物理傷害並提升攻速。"},
    {"id": "phantom", "name": "幻影俠盜", "cost": 4, "faction": "英雄團", "classes": ["靈能使"], "hp": 780, "atk": 74, "mana": 70, "skill": "玫瑰之舞", "skill_pcts": [2.05, 2.75, 6.80, 17.00], "skill_desc": "灑出飛牌玫瑰結界，對周圍敵人造成傷害並為友軍提供 220 護盾。"},
    {"id": "shade", "name": "隱月", "cost": 4, "faction": "英雄團", "classes": ["護衛"], "hp": 1000, "atk": 66, "mana": 75, "skill": "鬼斬", "skill_pcts": [1.85, 2.65, 5.40, 15.50], "skill_desc": "召喚精靈分身重擊前方，造成傷害並將敵人拉近暈眩 1.2 秒。"},
    {"id": "luminous", "name": "夜光", "cost": 5, "faction": "英雄團", "classes": ["法師", "學者"], "hp": 820, "atk": 65, "mana": 75, "skill": "絕對擊殺", "skill_pcts": [2.85, 4.10, 13.50, 999.99], "skill_desc": "融合光與暗極致魔力引爆目標，造成超高魔法傷害並為全隊回復 15 魔力。", "skill_4star_name": "真理・光暗湮滅", "skill_4star_desc": "【4★質變】引爆覆蓋全棋盤的光暗極光陣，造成 99999% 全圖傷害並為全隊回滿魔力！"},

    # --- 末日反抗軍 (5) ---
    {"id": "wild_hunter", "name": "狂豹獵人", "cost": 1, "faction": "末日反抗軍", "classes": ["射手"], "hp": 550, "atk": 52, "mana": 55, "skill": "狂野箭雨", "skill_pcts": [1.20, 1.85, 2.65, 3.30], "skill_desc": "騎乘美洲豹邊移動邊齊射弩箭，造成物理傷害。"},
    {"id": "battle_mage", "name": "煉獄巫師", "cost": 2, "faction": "末日反抗軍", "classes": ["靈能使"], "hp": 750, "atk": 56, "mana": 65, "skill": "死神降臨", "skill_pcts": [1.50, 2.15, 2.90, 3.40], "skill_desc": "召喚黑魔死神揮舞鐮刀橫掃，造成傷害並賦予周圍友軍減傷光環。"},
    {"id": "mechanic", "name": "機甲戰神", "cost": 3, "faction": "末日反抗軍", "classes": ["召喚師"], "hp": 790, "atk": 60, "mana": 75, "skill": "重裝砲台", "skill_pcts": [1.70, 2.40, 3.15, 3.75], "skill_desc": "部署自動追蹤火箭砲台協同輸出，並發射導彈造成範圍傷害。"},
    {"id": "blaster", "name": "爆拳槍神", "cost": 3, "faction": "末日反抗軍", "classes": ["先鋒"], "hp": 880, "atk": 68, "mana": 65, "skill": "地鳴重擊", "skill_pcts": [1.65, 2.35, 3.10, 3.70], "skill_desc": "引爆衝擊鎚重砸地面，造成範圍傷害與 280 自身護盾。"},
    {"id": "xenon", "name": "傑諾", "cost": 5, "faction": "末日反抗軍", "classes": ["砲手", "狙擊手"], "hp": 860, "atk": 92, "mana": 75, "skill": "超載模式", "skill_pcts": [2.80, 4.00, 13.00, 999.99], "skill_desc": "啟動全機甲武裝系統齊射雷射光束，對敵陣造成穿透傷害。", "skill_4star_name": "全武裝軌道砲", "skill_4star_desc": "【4★質變】從天降下覆蓋全場的巨型衛星雷射轟炸，造成 99999% 全圖穿透傷害！"},

    # --- 惡魔 (2) ---
    {"id": "demon_avenger", "name": "惡魔復仇者", "cost": 2, "faction": "惡魔", "classes": ["鬥士"], "hp": 840, "atk": 58, "mana": 0, "skill": "盾牌追擊", "skill_pcts": [1.55, 2.20, 2.95, 3.45], "skill_desc": "（被動/精氣）每 3 次普攻擲出追擊盾牌造成傷害並回復 10% 生命。"},
    {"id": "demon_slayer", "name": "惡魔殺手", "cost": 4, "faction": "惡魔", "classes": ["殺戮者"], "hp": 980, "atk": 85, "mana": 0, "skill": "惡魔覺醒", "skill_pcts": [2.30, 2.95, 8.50, 18.80], "skill_desc": "（被動/精氣）血量越低攻速越快，每 3 次普攻引發冥界劈砍造成高額傷害。"},

    # --- 超新星 (4) ---
    {"id": "angelic_buster", "name": "天使破壞者", "cost": 1, "faction": "超新星", "classes": ["靈能使"], "hp": 560, "atk": 48, "mana": 60, "skill": "三位一體", "skill_pcts": [1.30, 1.95, 2.80, 3.40], "skill_desc": "釋放粉紅偶像魔力波動造成魔法傷害，並為自己加上 180 護盾。"},
    {"id": "kaiser", "name": "凱撒", "cost": 3, "faction": "超新星", "classes": ["先鋒"], "hp": 910, "atk": 66, "mana": 70, "skill": "最終型態", "skill_pcts": [1.75, 2.45, 3.20, 3.80], "skill_desc": "變身為龍戰士型態獲得 320 護盾，並揮出劍雨造成範圍傷害。"},
    {"id": "cadena", "name": "卡蒂娜", "cost": 3, "faction": "超新星", "classes": ["殺戮者"], "hp": 740, "atk": 78, "mana": 55, "skill": "鎖鏈風暴", "skill_pcts": [1.95, 2.65, 3.40, 4.00], "skill_desc": "甩出暗黑鎖鏈將敵人拉扯重創，造成物理傷害並附帶吸血。"},
    {"id": "kain", "name": "凱殷", "cost": 4, "faction": "超新星", "classes": ["狙擊手"], "hp": 730, "atk": 88, "mana": 65, "skill": "死亡祝福", "skill_pcts": [2.40, 3.00, 9.20, 19.50], "skill_desc": "在遠方以暗影龍息狙擊目標，造成高額傷害並在目標殘血時直接處決。"},

    # --- 雷普族 (4) ---
    {"id": "khali", "name": "卡莉", "cost": 1, "faction": "雷普族", "classes": ["刺客"], "hp": 540, "atk": 58, "mana": 50, "skill": "虛空斬擊", "skill_pcts": [1.45, 2.20, 2.95, 3.45], "skill_desc": "持雙環刃瞬移貫穿目標，造成物理傷害。"},
    {"id": "illium", "name": "伊利恩", "cost": 2, "faction": "雷普族", "classes": ["召喚師"], "hp": 650, "atk": 52, "mana": 70, "skill": "水晶共鳴", "skill_pcts": [1.50, 2.15, 2.90, 3.40], "skill_desc": "召喚古代水晶與機械僕從發射光束，造成魔法傷害。"},
    {"id": "ark", "name": "亞克", "cost": 4, "faction": "雷普族", "classes": ["鬥士"], "hp": 990, "atk": 82, "mana": 65, "skill": "深淵侵蝕", "skill_pcts": [2.20, 2.85, 7.60, 18.00], "skill_desc": "切換幽靈侵蝕型態狂暴突襲，造成傷害並恐懼周圍敵人 1 秒。"},
    {"id": "adele", "name": "阿戴爾", "cost": 5, "faction": "雷普族", "classes": ["決鬥者", "召喚師"], "hp": 1050, "atk": 92, "mana": 60, "skill": "無限劍製", "skill_pcts": [2.90, 4.30, 14.00, 999.99], "skill_desc": "召喚數十把乙太浮游劍環繞並齊射敵陣，造成高額混合傷害。", "skill_4star_name": "萬劍歸宗・乙太領域", "skill_4star_desc": "【4★質變】召喚覆蓋全圖的百把乙太巨劍如暴雨齊射，造成 99999% 全圖毀滅傷害！"},

    # --- 阿尼瑪 (3) ---
    {"id": "hoyoung", "name": "虎影", "cost": 2, "faction": "阿尼瑪", "classes": ["刺客"], "hp": 630, "atk": 64, "mana": 55, "skill": "分身符", "skill_pcts": [1.65, 2.35, 3.10, 3.50], "skill_desc": "召出幻影分身同時夾擊目標，造成物理傷害並短暫閃避普攻。"},
    {"id": "ren", "name": "蓮", "cost": 2, "faction": "阿尼瑪", "classes": ["決鬥者"], "hp": 700, "atk": 61, "mana": 55, "skill": "梅花劍舞", "skill_pcts": [1.60, 2.30, 3.05, 3.50], "skill_desc": "施展迅捷梅花劍法連擊，造成物理傷害並提升自身 30% 攻速。"},
    {"id": "lara", "name": "菈菈", "cost": 3, "faction": "阿尼瑪", "classes": ["召喚師"], "hp": 690, "atk": 52, "mana": 75, "skill": "龍脈噴發", "skill_pcts": [1.65, 2.40, 3.15, 3.75], "skill_desc": "喚醒自然龍脈精靈噴發，造成魔法傷害並治癒鄰近友軍 180 生命。"},

    # --- 曉之陣 (2) ---
    {"id": "hayato", "name": "劍豪", "cost": 3, "faction": "曉之陣", "classes": ["決鬥者"], "hp": 810, "atk": 76, "mana": 60, "skill": "一閃", "skill_pcts": [1.95, 2.70, 3.45, 4.00], "skill_desc": "拔刀化作閃光直線斬過敵陣，造成必中暴擊傷害。"},
    {"id": "kanna", "name": "陰陽師", "cost": 4, "faction": "曉之陣", "classes": ["學者"], "hp": 760, "atk": 58, "mana": 75, "skill": "鬼神召喚", "skill_pcts": [1.95, 2.70, 6.20, 16.50], "skill_desc": "展開妖魔靈力結界，對全場敵人造成傷害並大幅降低其回魔速度。"},

    # --- 江湖 (2) ---
    {"id": "mo_xuan", "name": "墨玄", "cost": 3, "faction": "江湖", "classes": ["鬥士"], "hp": 890, "atk": 72, "mana": 60, "skill": "神功：破天", "skill_pcts": [1.90, 2.60, 3.35, 3.90], "skill_desc": "運轉玄山武學破天重拳，造成物理傷害並震暈目標 1 秒。"},
    {"id": "lynn", "name": "琳恩", "cost": 4, "faction": "江湖", "classes": ["靈能使"], "hp": 810, "atk": 60, "mana": 70, "skill": "森靈守護", "skill_pcts": [1.75, 2.60, 5.00, 15.00], "skill_desc": "召喚森林守護靈為全隊賦予 240 護盾並持續回復 200 生命。"},

    # --- 朋友世界 (1) ---
    {"id": "kinesis", "name": "凱內西斯", "cost": 5, "faction": "朋友世界", "classes": ["法師", "學者"], "hp": 840, "atk": 60, "mana": 80, "skill": "終極技-梅泰利爾", "skill_pcts": [3.00, 4.50, 15.00, 999.99], "skill_desc": "以超強念動力降下巨型隕石砸向敵陣，造成範圍魔法傷害與暈眩。", "skill_4star_name": "念力終焉・巨型隕石雨", "skill_4star_desc": "【4★質變】念力抬起整片大地與巨型隕石砸毀全場，造成 99999% 全圖傷害並暈眩 3 秒！"},

    # --- 超越者 (1) ---
    {"id": "zero", "name": "神之子", "cost": 5, "faction": "超越者", "classes": ["先鋒", "決鬥者"], "hp": 1150, "atk": 88, "mana": 70, "skill": "時間扭曲", "skill_pcts": [2.60, 3.60, 11.00, 999.99], "skill_desc": "阿爾法與貝塔雙人合擊並扭曲時間，造成傷害、暈眩敵人並獲得 400 護盾。", "skill_4star_name": "超越者・時間靜止審判", "skill_4star_desc": "【4★質變】凍結全場敵人時間 3 秒後引爆全圖時空裂隙，造成 99999% 毀滅傷害！"},
]

# ==========================================
# 4. 海克斯／楓葉能力卡資料庫（銀階 21、金階 21、稜鏡階 21，共 63 張）
# ==========================================
AUGMENT_TRIGGER_ODDS = {
    1: {"銀階": 50, "金階": 30, "稜鏡階": 20},
    11: {"銀階": 30, "金階": 40, "稜鏡階": 30},
    21: {"銀階": 25, "金階": 35, "稜鏡階": 40},
}

AUGMENTS = {
    "銀階": [
        {"id": "silver_maple_fund", "name": "楓幣紅包", "category": "營運經濟", "desc": "立即獲得 10 金幣，且每回合額外獲得 1 點利息上限。"},
        {"id": "silver_monster_park", "name": "怪物公園入場券", "category": "營運經濟", "desc": "每贏得 1 場玩家或野怪戰鬥，額外獲得 2 金幣。"},
        {"id": "silver_frugal_finance", "name": "小資族理財術", "category": "營運經濟", "desc": "回合結束時若持有金幣少於 10G，下回合額外獲得 3 金幣。"},
        {"id": "silver_free_market", "name": "自由市場擺攤", "category": "營運經濟", "desc": "立即獲得 4 金幣，且出售任何棋子時額外多獲得 1 金幣（1 費卡賣出變 2G）。"},
        {"id": "silver_free_reroll", "name": "黃金鐵鎚 D 牌券", "category": "D牌賭博", "desc": "獲得 6 次免費刷新商店次數，並獲得 2 金幣。"},
        {"id": "silver_occult_cube", "name": "可疑的方塊", "category": "D牌賭博", "desc": "商店每次刷新時，有 25% 機率出現 1 隻自帶隨機基礎散件的棋子。"},
        {"id": "silver_60_scroll", "name": "60% 裝備強化卷", "category": "D牌賭博", "desc": "立即獲得 2 個隨機基礎散件，並獲得 3 金幣。"},
        {"id": "silver_gachapon", "name": "轉蛋機試手氣", "category": "D牌賭博", "desc": "立即獲得 3 隻隨機 1 費「2 星」棋子（若備戰席滿則自動轉為等值金幣）。"},
        {"id": "silver_emblem_adventurer", "name": "冒險家紋章", "category": "人口與轉職", "desc": "隊伍額外視同擁有 +1「冒險家」羈絆，並獲得 1 隻聖騎士。"},
        {"id": "silver_emblem_cygnus", "name": "皇家騎士團紋章", "category": "人口與轉職", "desc": "隊伍額外視同擁有 +1「皇家騎士團」羈絆，並獲得 1 隻聖魂劍士。"},
        {"id": "silver_emblem_duelist", "name": "決鬥者紋章", "category": "人口與轉職", "desc": "隊伍額外視同擁有 +1「決鬥者」羈絆，並獲得 1 隻閃雷悍將。"},
        {"id": "silver_emblem_mage", "name": "法師紋章", "category": "人口與轉職", "desc": "隊伍額外視同擁有 +1「法師」羈絆，並獲得 1 隻火毒。"},
        {"id": "silver_legion_grid", "name": "聯盟戰地：攻擊方陣", "category": "戰力強化", "desc": "全體友軍獲得 +10% 攻速與 +10% 物理／魔法傷害。"},
        {"id": "silver_legion_def", "name": "聯盟戰地：防禦方陣", "category": "戰力強化", "desc": "全體友軍獲得 +20 物理防禦與 +20 魔法防禦。"},
        {"id": "silver_power_elixir", "name": "超級藥水補給", "category": "戰力強化", "desc": "全體友軍獲得 12% 全能吸血，溢出治療量會轉化為護盾。"},
        {"id": "silver_starforce_10", "name": "初級星力強化（10 星）", "category": "戰力強化", "desc": "棋子每攜帶 1 件基礎散件或成裝，獲得 +80 最大生命與 +8% 雙攻。"},
        {"id": "silver_haste", "name": "疾風步", "category": "戰力強化", "desc": "開戰前 6 秒，全體友軍移動速度提升 50%，並獲得 +15% 閃避率。"},
        {"id": "silver_hero_soul_master", "name": "專屬強化：太陽與月亮", "category": "英雄專屬", "desc": "獲得 1 隻聖魂劍士；施放宇宙爆裂時範圍擴大並暈眩敵人 1.5 秒。"},
        {"id": "silver_hero_fp", "name": "專屬強化：劇毒領域蔓延", "category": "英雄專屬", "desc": "獲得 1 隻火毒；毒霧範圍擴大 1 格，且中毒敵人受到的傷害提高 12%。"},
        {"id": "silver_hero_mihile", "name": "專屬強化：光之守護聖盾", "category": "英雄專屬", "desc": "獲得 1 隻米哈逸；施放光之守護時，為周圍 1 格友軍施加等量護盾並反彈近戰傷害。"},
        {"id": "silver_hero_hoyoung", "name": "專屬強化：百鬼夜行分身", "category": "英雄專屬", "desc": "獲得 1 隻虎影；每次施法在場上召喚 1 個擁有本體 50% 屬性的分身（上限 3 個）。"},
    ],
    "金階": [
        {"id": "gold_rich_get_richer", "name": "超級富翁", "category": "營運經濟", "desc": "立即獲得 15 金幣，最高利息上限提升至 7 金幣。"},
        {"id": "gold_sunday_maple", "name": "星期天楓之谷", "category": "營運經濟", "desc": "每過 3 個回合隨機獲得一項大禮：12 金幣、8 點經驗值或 2 個基礎散件裝備。"},
        {"id": "gold_burning_12", "name": "燃燒伺服器（1+2）", "category": "營運經濟", "desc": "每當你花費 4 金幣購買經驗值時，額外再獲得 2 點經驗值。"},
        {"id": "gold_culvert", "name": "公會每週水路獎勵", "category": "營運經濟", "desc": "全隊戰鬥中每造成 1,000 點總傷害累積 1 積分，結算每 5 積分兌換 1 金幣（每回合上限 6G）。"},
        {"id": "gold_golden_ticket", "name": "皇家黃金券", "category": "D牌賭博", "desc": "每次刷新商店有 40% 機率免費再刷新一次。"},
        {"id": "gold_cursed_scroll", "name": "10% 詛咒攻擊卷軸", "category": "D牌賭博", "desc": "立即獲得 1 件隨機成裝與 6 金幣，但你的玩家血量立刻失去 15 點。"},
        {"id": "gold_black_cube", "name": "恢復方塊重鑄", "category": "D牌賭博", "desc": "每回合開始時，裝備欄上的所有散件與成裝隨機重鑄為同階級其他裝備；立即獲得 1 個散件。"},
        {"id": "gold_starforce_17", "name": "17 星力保護券", "category": "D牌賭博", "desc": "每次成功合出「3 星棋子」時，立即獲得 10 金幣與 2 次免費刷新。"},
        {"id": "gold_team_size_1", "name": "新星招募令", "category": "人口與轉職", "desc": "我方最大上場人數 +1，並獲得 4 金幣。"},
        {"id": "gold_job_coin", "name": "自由轉職硬幣", "category": "人口與轉職", "desc": "獲得 1 個自由轉職硬幣（可為隊伍隨機增加 1 個已上場羈絆）與 1 個隨機散件。"},
        {"id": "gold_emblem_heroes", "name": "英雄團紋章", "category": "人口與轉職", "desc": "隊伍額外視同擁有 +1「英雄團」羈絆，並獲得 1 隻精靈遊俠。"},
        {"id": "gold_emblem_assassin", "name": "刺客紋章", "category": "人口與轉職", "desc": "隊伍額外視同擁有 +1「刺客」羈絆，並獲得 1 隻暗夜行者。"},
        {"id": "gold_hexa_core", "name": "HEXA 矩陣核心", "category": "戰力強化", "desc": "全體友軍開戰獲得 250 護盾與 +20% 技能傷害。"},
        {"id": "gold_legion_6000", "name": "聯盟戰地 6,000 級", "category": "戰力強化", "desc": "場上每啟動 1 個不同的羈絆，全體友軍獲得 +5% 雙攻、+5% 攻速與 +60 最大生命。"},
        {"id": "gold_mu_lung", "name": "武陵道場修煉", "category": "戰力強化", "desc": "戰鬥中存活到最後的我方棋子，每回合永久獲得 +8 雙攻與 +60 最大生命（可無限疊加）。"},
        {"id": "gold_gollux_4", "name": "頂培四件套共鳴", "category": "戰力強化", "desc": "場上攜帶 2 件以上成裝的棋子，獲得 +25% 暴擊率並無視目標 25% 雙防。"},
        {"id": "gold_bod", "name": "天上氣息守護", "category": "戰力強化", "desc": "全體友軍開戰獲得相當於最大生命 25% 的護盾，護盾存在期間免疫控制效果。"},
        {"id": "gold_hero_aran", "name": "專屬強化：腎上腺素爆發", "category": "英雄專屬", "desc": "獲得 1 隻狂狼勇士；獲得 +35% 攻速且普攻附帶濺射傷害。"},
        {"id": "gold_hero_bishop", "name": "專屬強化：復仇天使降臨", "category": "英雄專屬", "desc": "獲得 1 隻主教；放棄治療轉為高攻速光束轟炸姿態，技能傷害翻倍並削弱目標魔防。"},
        {"id": "gold_hero_lara", "name": "專屬強化：大地龍脈爆發", "category": "英雄專屬", "desc": "獲得 1 隻菈菈；場上每有 1 名召喚師或阿尼瑪，菈菈最大魔力降低 10 點且技能附帶擊飛。"},
        {"id": "gold_hero_hayato", "name": "專屬強化：神速拔刀一閃", "category": "英雄專屬", "desc": "獲得 1 隻劍豪；獲得 30% 全能吸血，每次暴擊時額外回復 10 點魔力。"},
    ],
    "稜鏡階": [
        {"id": "prismatic_windfall", "name": "彩虹楓葉寶箱", "category": "營運經濟", "desc": "立即獲得 32 金幣，並將你的等級經驗額外推進 8 點。"},
        {"id": "prismatic_hyper_burn", "name": "極限燃燒 MAX", "category": "營運經濟", "desc": "購買經驗值所需金幣永久從 4G 降為 2G，並立即獲得 12 點經驗值。"},
        {"id": "prismatic_maple_tycoon", "name": "楓葉點數大亨", "category": "營運經濟", "desc": "立即獲得 24 金幣，最高利息上限提升至 10 金幣（存滿 100G 可領 10G 利息）。"},
        {"id": "prismatic_golden_apple", "name": "黃金蘋果大豐收", "category": "營運經濟", "desc": "立即獲得 15 金幣、2 件隨機成裝以及 1 隻隨機 5 費傳說棋子。"},
        {"id": "prismatic_high_roller", "name": "終極賭徒之魂", "category": "D牌賭博", "desc": "每次升級時獲得 4 次免費刷新；商店出現高費卡機率大幅提升。"},
        {"id": "prismatic_violet_cube", "name": "閃炫方塊：三排傳說", "category": "D牌賭博", "desc": "商店刷新時有 30% 機率直接刷出「2 星」棋子（售價僅加 1G），並立即獲得 8 次免費刷新。"},
        {"id": "prismatic_starforce_22", "name": "22 星力衝裝狂熱", "category": "D牌賭博", "desc": "你場上所有「3 星棋子」獲得 +45% 雙攻、+45% 最大生命與 25% 全能吸血。"},
        {"id": "prismatic_pandora_box", "name": "潘朵拉的神秘盒", "category": "D牌賭博", "desc": "每回合開始時，備戰席最右側的棋子會隨機變身為「高 1 費」的同星級棋子（最高 5 費）。"},
        {"id": "prismatic_team_size_2", "name": "聯盟大軍壓境", "category": "人口與轉職", "desc": "我方最大上場人數 +2，全隊獲得 +15% 最大生命。"},
        {"id": "prismatic_double_coin", "name": "雙倍自由轉職", "category": "人口與轉職", "desc": "立即獲得 2 個自由轉職效果（隨機強化已上場羈絆），且我方最大上場人數 +1。"},
        {"id": "prismatic_adventurer_order", "name": "冒險家聯盟令", "category": "人口與轉職", "desc": "隊伍額外視同擁有 +2「冒險家」羈絆，並獲得 1 隻黑騎士與 1 隻冰雷。"},
        {"id": "prismatic_master_emblems", "name": "全職大師紋章庫", "category": "人口與轉職", "desc": "立即獲得「決鬥者」、「法師」與「護衛」各 +1 羈絆加成，並獲得 6 金幣。"},
        {"id": "prismatic_sixth_job", "name": "六轉起源覺醒", "category": "戰力強化", "desc": "開戰 5 秒後，全體友軍回復 40% 魔力並獲得 +35% 傷害增幅。"},
        {"id": "prismatic_legion_8500", "name": "聯盟戰地 8,500 級", "category": "戰力強化", "desc": "場上每啟動 1 個不同的羈絆，全體友軍獲得 +10% 雙攻、+10% 攻速與 +120 最大生命。"},
        {"id": "prismatic_arcane_umbra", "name": "神秘冥界套裝解放", "category": "戰力強化", "desc": "立即獲得 2 件頂級成裝；我方棋子每裝備 1 件成裝，技能傷害額外提升 20%。"},
        {"id": "prismatic_node_max", "name": "核心寶石滿級共鳴", "category": "戰力強化", "desc": "全體友軍技能傷害提升 35%，且技能可以觸發暴擊（基礎暴擊率 +25%）。"},
        {"id": "prismatic_eternal_armor", "name": "永恆防具霸體領域", "category": "戰力強化", "desc": "開戰前 8 秒，全體友軍獲得 40% 傷害減免與控制免疫，並每秒回復 5% 最大生命。"},
        {"id": "prismatic_hero_zero", "name": "專屬強化：雙子時間聖域", "category": "英雄專屬", "desc": "獲得 1 隻神之子；雙防提升 50% 並在首次瀕死時倒轉時間回滿生命。"},
        {"id": "prismatic_hero_nl", "name": "專屬強化：四飛閃・分身", "category": "英雄專屬", "desc": "獲得 1 隻夜使者；每次施法額外向血量最低的 2 名敵人投擲飛鏢，擊殺後重置 50% 魔力。"},
        {"id": "prismatic_hero_adele", "name": "專屬強化：無限乙太劍陣", "category": "英雄專屬", "desc": "獲得 1 隻阿戴爾；場上常駐 6 把自動索敵的乙太劍，每次召喚劍陣全隊攻速提升 15%。"},
        {"id": "prismatic_hero_kinesis", "name": "專屬強化：終極技・梅泰利爾", "category": "英雄專屬", "desc": "獲得 1 隻凱內西斯；開戰直接滿魔力，技能改為召喚巨型列車砸向敵方密集區並暈眩 2 秒。"},
    ],
}

# ==========================================
# 5. 裝備與合成系統資料庫（6 件初始裝備 × 6 件 = 21 件成裝閉環＋重鑄器）
# ==========================================
BASE_ITEMS = {
    "sword": {"id": "sword", "name": "暴風巨劍", "short": "劍", "color": "#f97316", "stats": {"atk": 15}, "desc": "基礎物理裝備：+15 物理攻擊力。"},
    "rod": {"id": "rod", "name": "魔力魔杖", "short": "杖", "color": "#a855f7", "stats": {"skill_pct": 0.15}, "desc": "基礎法師裝備：+15% 技能傷害。"},
    "bow": {"id": "bow", "name": "精靈反曲弓", "short": "弓", "color": "#22c55e", "stats": {"as_pct": 0.15}, "desc": "基礎攻速裝備：+15% 攻擊速度。"},
    "tear": {"id": "tear", "name": "女神之淚", "short": "淚", "color": "#38bdf8", "stats": {"mana": 15}, "desc": "基礎回魔裝備：開戰獲得 +15 起始魔力。"},
    "vest": {"id": "vest", "name": "騎士鎖子甲", "short": "甲", "color": "#94a3b8", "stats": {"hp": 150, "armor": 15}, "desc": "基礎防禦裝備：+150 最大生命、+15 雙防減傷。"},
    "belt": {"id": "belt", "name": "巨人腰帶", "short": "腰", "color": "#ef4444", "stats": {"hp": 250}, "desc": "基礎坦度裝備：+250 最大生命。"},
}

CRAFTED_ITEMS = {
    "sword+sword": {"id": "sword+sword", "name": "無盡戰刃", "role": "物理/刺客", "recipe": ["sword", "sword"], "stats": {"atk": 40, "crit_pct": 0.25}, "desc": "+40 物攻、+25% 暴擊率（暴擊造成 1.6 倍傷害）。"},
    "rod+sword": {"id": "rod+sword", "name": "海克斯科技槍刃", "role": "雙修/吸血", "recipe": ["sword", "rod"], "stats": {"atk": 25, "skill_pct": 0.25, "lifesteal": 0.20}, "desc": "+25 物攻、+25% 技能傷害，並附帶 20% 全能吸血。"},
    "bow+sword": {"id": "bow+sword", "name": "巨人殺手", "role": "物理/射手", "recipe": ["sword", "bow"], "stats": {"atk": 25, "as_pct": 0.25, "giant_slayer": 0.25}, "desc": "+25 物攻、+25% 攻速，對高生命目標額外造成 25% 傷害。"},
    "sword+tear": {"id": "sword+tear", "name": "精進之矛", "role": "戰士/技能", "recipe": ["sword", "tear"], "stats": {"atk": 25, "mana": 20, "onhit_mana": 6}, "desc": "+25 物攻、+20 起始魔力，每次普攻額外回復 6 魔力。"},
    "sword+vest": {"id": "sword+vest", "name": "守護天使", "role": "戰士/保命", "recipe": ["sword", "vest"], "stats": {"atk": 25, "armor": 25, "revive": 1}, "desc": "+25 物攻、+25 雙防減傷；首次陣亡時立即復活並回復 45% 生命。"},
    "belt+sword": {"id": "belt+sword", "name": "史特拉克手套", "role": "鬥士/前排", "recipe": ["sword", "belt"], "stats": {"atk": 25, "hp": 350, "shield": 280}, "desc": "+25 物攻、+350 生命，開戰獲得 280 點護盾。"},
    "rod+rod": {"id": "rod+rod", "name": "死亡之帽", "role": "法師/爆發", "recipe": ["rod", "rod"], "stats": {"skill_pct": 0.55}, "desc": "極致法術強化：+55% 技能傷害。"},
    "bow+rod": {"id": "bow+rod", "name": "鬼索的狂暴之刃", "role": "持續輸出", "recipe": ["rod", "bow"], "stats": {"skill_pct": 0.20, "as_pct": 0.20, "rage_as": 0.06}, "desc": "+20% 技傷、+20% 攻速，每次普攻疊加 +6% 攻速。"},
    "rod+tear": {"id": "rod+tear", "name": "大天使之杖", "role": "法師/成長", "recipe": ["rod", "tear"], "stats": {"skill_pct": 0.30, "mana": 25, "cast_ap": 0.15}, "desc": "+30% 技傷、+25 起始魔力，每次施法額外獲得 +15% 技傷。"},
    "rod+vest": {"id": "rod+vest", "name": "星界法典盾", "role": "法師/防禦", "recipe": ["rod", "vest"], "stats": {"skill_pct": 0.25, "armor": 25, "shield": 260}, "desc": "+25% 技傷、+25 雙防減傷，開戰獲得 260 魔法護盾。"},
    "belt+rod": {"id": "belt+rod", "name": "莫雷洛秘典", "role": "法師/灼燒", "recipe": ["rod", "belt"], "stats": {"skill_pct": 0.25, "hp": 300, "burn": 25}, "desc": "+25% 技傷、+300 生命，攻擊附帶每秒 25 點真實灼燒。"},
    "bow+bow": {"id": "bow+bow", "name": "疾射火砲", "role": "射手/狙擊", "recipe": ["bow", "bow"], "stats": {"as_pct": 0.45, "range_bonus": 1.0}, "desc": "+45% 攻擊速度，且攻擊距離 +1 格。"},
    "bow+tear": {"id": "bow+tear", "name": "斯塔緹克電刃", "role": "攻速/魔傷", "recipe": ["bow", "tear"], "stats": {"as_pct": 0.25, "mana": 20, "spark": 55}, "desc": "+25% 攻速、+20 起始魔力，普攻附帶 55 點連鎖電擊傷害。"},
    "bow+vest": {"id": "bow+vest", "name": "泰坦的堅決", "role": "戰士/雙修", "recipe": ["bow", "vest"], "stats": {"as_pct": 0.20, "armor": 25, "atk": 20, "skill_pct": 0.20}, "desc": "+20% 攻速、+25 雙防減傷、+20 物攻與 +20% 技傷。"},
    "belt+bow": {"id": "belt+bow", "name": "納什之牙", "role": "法師/攻速", "recipe": ["bow", "belt"], "stats": {"as_pct": 0.35, "hp": 300, "skill_pct": 0.20}, "desc": "+35% 攻速、+300 生命、+20% 技能傷害。"},
    "tear+tear": {"id": "tear+tear", "name": "藍霸符", "role": "法師/高頻", "recipe": ["tear", "tear"], "stats": {"mana": 40, "refund_mana": 15}, "desc": "+40 起始魔力，每次施放技能後立即回復 15 點魔力。"},
    "tear+vest": {"id": "tear+vest", "name": "冰霜之心", "role": "坦克/控場", "recipe": ["tear", "vest"], "stats": {"mana": 20, "armor": 35, "hp": 200}, "desc": "+20 起始魔力、+35 雙防減傷、+200 生命。"},
    "belt+tear": {"id": "belt+tear", "name": "救贖聖杯", "role": "輔助/坦克", "recipe": ["tear", "belt"], "stats": {"mana": 20, "hp": 350, "regen": 25}, "desc": "+20 起始魔力、+350 生命，每秒回復 25 點生命。"},
    "vest+vest": {"id": "vest+vest", "name": "棘刺背心", "role": "純坦/反傷", "recipe": ["vest", "vest"], "stats": {"armor": 65, "hp": 250, "thorns": 28}, "desc": "+65 雙防減傷、+250 生命，受擊反彈 28 點傷害。"},
    "belt+vest": {"id": "belt+vest", "name": "日炎斗篷", "role": "純坦/灼燒", "recipe": ["vest", "belt"], "stats": {"armor": 30, "hp": 450, "burn": 30}, "desc": "+30 雙防減傷、+450 生命，每秒對敵人造成 30 點灼燒傷害。"},
    "belt+belt": {"id": "belt+belt", "name": "狂徒鎧甲", "role": "純坦/續戰", "recipe": ["belt", "belt"], "stats": {"hp": 750, "regen": 45}, "desc": "+750 最大生命，每秒回復 45 點生命。"},
}

CONSUMABLES = {
    "reforger": {"id": "reforger", "name": "裝備重鑄器", "short": "鑄", "color": "#f43f5e", "max_per_game": 5, "desc": "消耗品（可疊加，單場上限 5 個）：對已穿戴裝備的角色使用，將其身上的「全部裝備」隨機重鑄為同階級的不同裝備並掉落回裝備欄。"},
    "remover": {"id": "remover", "name": "裝備消磁器", "short": "磁", "color": "#38bdf8", "desc": "消耗品（可疊加）：對已穿戴裝備的角色使用，將其身上的全部裝備安全拔除並放回裝備欄（不會改變裝備內容）。"},
    "duplicator_1g": {"id": "duplicator_1g", "name": "1G專用複製器", "short": "1複", "color": "#4ade80", "desc": "消耗品（可疊加）：對場上或備戰席的「1 費角色」使用，立即複製 1 隻同星級該角色到備戰席（不受裝備欄限制，使用後消耗）。"},
    "duplicator_3g": {"id": "duplicator_3g", "name": "3G專用複製器", "short": "3複", "color": "#38bdf8", "desc": "消耗品（可疊加，低機率掉落）：對「1～3 費角色」使用，立即複製 1 隻同星級該角色到備戰席（不受裝備欄限制，使用後消耗）。"},
    "duplicator_5g": {"id": "duplicator_5g", "name": "5G傳說複製器", "short": "5複", "color": "#f59e0b", "desc": "消耗品（可疊加，僅魔王關低機率掉落）：對「1～5 費任意角色」使用，立即複製 1 隻同星級該角色到備戰席（不受裝備欄限制，使用後消耗）。"},
}

# ==========================================
# 6. 自動羈絆計算引擎（同角色不重複計算羈絆）
# ==========================================
def calculate_synergies(board_names):
    unique_names = set(board_names)
    faction_counts = {}
    class_counts = {}

    for champ in CHAMPIONS:
        if champ["name"] in unique_names:
            f = champ["faction"]
            faction_counts[f] = faction_counts.get(f, 0) + 1
            for c in champ["classes"]:
                class_counts[c] = class_counts.get(c, 0) + 1

    active_factions = {}
    for f, count in faction_counts.items():
        bps = FACTIONS[f]["breakpoints"]
        tier = max([b for b in bps if count >= b], default=0)
        active_factions[f] = {"count": count, "active_tier": tier, "breakpoints": bps}

    active_classes = {}
    for c, count in class_counts.items():
        bps = CLASSES[c]["breakpoints"]
        tier = max([b for b in bps if count >= b], default=0)
        active_classes[c] = {"count": count, "active_tier": tier, "breakpoints": bps}

    return {"factions": active_factions, "classes": active_classes}

# ==========================================
# 6. 匯出成 JSON 供網頁版或遊戲主程式讀取
# ==========================================
def export_json(filename="game_data.json"):
    data = {
        "star_multipliers": STAR_MULTIPLIERS,
        "factions": FACTIONS,
        "classes": CLASSES,
        "champions": CHAMPIONS,
        "augments": AUGMENTS,
        "augment_trigger_odds": AUGMENT_TRIGGER_ODDS,
        "base_items": BASE_ITEMS,
        "crafted_items": CRAFTED_ITEMS,
        "consumables": CONSUMABLES,
    }
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    total_augments = sum(len(v) for v in AUGMENTS.values())
    print(f"✅ 已成功匯出 {filename}（{len(CHAMPIONS)} 隻角色、{total_augments} 張能力卡、{len(BASE_ITEMS)} 件初始裝備、{len(CRAFTED_ITEMS)} 件合成裝備）")

if __name__ == "__main__":
    # 測試一組 4 人陣容
    test_board = ["聖魂劍士", "米哈逸", "狂狼勇士", "神之子"]
    result = calculate_synergies(test_board)
    print("=== 場上陣容羈絆測試 ===")
    print("勢力羈絆：", result["factions"])
    print("職業羈絆：", result["classes"])
    export_json()
