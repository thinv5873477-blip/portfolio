import json

# ==========================================
# 1. 經典楓之谷怪物圖鑑與技能參數庫
# ==========================================
MONSTERS = {
    # --- Ch.1 楓之島 ---
    "嫩寶": {"id": "snail", "region": "楓之島", "is_boss": False, "hp": 220, "atk": 18, "mana": 0, "skill_type": "none", "desc": "無技能"},
    "藍寶": {"id": "blue_snail", "region": "楓之島", "is_boss": False, "hp": 280, "atk": 22, "mana": 0, "skill_type": "none", "desc": "無技能"},
    "紅寶": {"id": "red_snail", "region": "楓之島", "is_boss": False, "hp": 320, "atk": 28, "mana": 0, "skill_type": "none", "desc": "無技能"},
    "蝸牛長老": {
        "id": "mano", "region": "楓之島", "is_boss": True, "hp": 1400, "atk": 45, "mana": 0,
        "skill_type": "hp_threshold_summon", "params": {"hp_pct": 0.5, "summons": ["嫩寶", "藍寶", "紅寶"]},
        "desc": "生命降至50%時召喚嫩寶、藍寶、紅寶各1隻"
    },

    # --- Ch.2 魔法森林 ---
    "綠水靈": {
        "id": "slime", "region": "魔法森林", "is_boss": False, "hp": 420, "atk": 32, "mana": 60,
        "skill_type": "self_hp_aoe", "params": {"self_hp_cost": 0.08, "radius": 1, "dmg": 65},
        "desc": "消耗自身8%生命對周圍1格內的敵人造成傷害"
    },
    "木妖": {
        "id": "stump", "region": "魔法森林", "is_boss": False, "hp": 580, "atk": 28, "mana": 0,
        "skill_type": "passive_phys_dr", "params": {"phys_dr": 0.20},
        "desc": "被動：受到的物理傷害減少20%"
    },
    "斧木妖": {
        "id": "axe_stump", "region": "魔法森林", "is_boss": False, "hp": 540, "atk": 46, "mana": 60,
        "skill_type": "heavy_armor_break", "params": {"dmg": 95, "armor_shred": 15, "duration": 3.0},
        "desc": "重擊單體並降低目標物理防禦3秒"
    },
    "黑斧木妖": {
        "id": "dark_axe_stump", "region": "魔法森林", "is_boss": False, "hp": 620, "atk": 52, "mana": 60,
        "skill_type": "heavy_stun", "params": {"dmg": 110, "stun": 1.0},
        "desc": "重擊單體並擊暈1秒"
    },
    "超級綠水靈": {
        "id": "king_slime", "region": "魔法森林", "is_boss": True, "hp": 2600, "atk": 70, "mana": 90,
        "skill_type": "king_slime_combo",
        "params": {"hp_pct": 0.75, "summons": ["綠水靈", "綠水靈", "綠水靈", "綠水靈"], "cast_time": 0.75, "global_dmg": 110, "knockup": 1.0},
        "desc": "被動：生命降至75%時召喚4隻綠水靈；主動：吟唱0.75秒跳躍對全場敵人造成傷害並擊飛1秒"
    },

    # --- Ch.3 弓箭手村＆奇幻村 ---
    "肥肥": {
        "id": "pig", "region": "弓箭手村", "is_boss": False, "hp": 650, "atk": 48, "mana": 60,
        "skill_type": "charge_stun", "params": {"dmg": 85, "stun": 0.8},
        "desc": "衝撞一個單位並擊暈0.8秒"
    },
    "鋼鐵肥肥": {
        "id": "iron_hog", "region": "弓箭手村", "is_boss": False, "hp": 820, "atk": 56, "mana": 70,
        "skill_type": "line_charge", "params": {"dmg": 115},
        "desc": "向一直線的單位衝撞對路徑的敵人造成傷害"
    },
    "菇菇寶貝": {"id": "orange_mushroom", "region": "弓箭手村", "is_boss": False, "hp": 600, "atk": 50, "mana": 0, "skill_type": "none", "desc": "無技能"},
    "刺菇菇": {
        "id": "horny_mushroom", "region": "奇幻村", "is_boss": False, "hp": 760, "atk": 45, "mana": 0,
        "skill_type": "passive_reflect", "params": {"reflect_dmg": 28},
        "desc": "被動：受到近戰普攻時反彈固定物理傷害"
    },
    "殭屍菇菇": {
        "id": "zombie_mushroom", "region": "奇幻村", "is_boss": False, "hp": 720, "atk": 54, "mana": 0,
        "skill_type": "death_poison_cloud", "params": {"radius": 1, "dps": 35, "duration": 3.0},
        "desc": "死亡時在原地留下毒霧，對周圍1格敵人造成持續中毒傷害"
    },
    "菇菇王": {
        "id": "mushmom", "region": "奇幻村", "is_boss": True, "hp": 4200, "atk": 95, "mana": 85,
        "skill_type": "channel_aoe_knockup", "params": {"cast_time": 1.0, "radius": 1, "dmg": 210, "knockup": 1.0},
        "desc": "壓制：吟唱1秒，擊飛周圍1格的敵軍1秒並對單位造成傷害"
    },

    # --- Ch.4 冰原雪域 ---
    "小雪吉拉": {
        "id": "jr_yeti", "region": "冰原雪域", "is_boss": False, "hp": 680, "atk": 52, "mana": 0,
        "skill_type": "death_transform", "params": {"transform_to": "雪吉拉"},
        "desc": "死亡時變身成雪吉拉"
    },
    "雪吉拉": {
        "id": "yeti", "region": "冰原雪域", "is_boss": False, "hp": 1150, "atk": 85, "mana": 70,
        "skill_type": "channel_single_smash", "params": {"cast_time": 0.75, "dmg": 220},
        "desc": "吟唱0.75秒對一個單位重擊造成傷害"
    },
    "企鵝王": {
        "id": "pepe", "region": "冰原雪域", "is_boss": False, "hp": 750, "atk": 68, "mana": 60,
        "skill_type": "ice_breath", "params": {"dmg": 120, "slow": 0.30, "duration": 2.0},
        "desc": "噴射寒冰吐息造成魔法傷害並附帶緩速"
    },
    "雪吉拉與企鵝王": {
        "id": "yeti_and_pepe", "region": "冰原雪域", "is_boss": False, "hp": 1500, "atk": 92, "mana": 0,
        "skill_type": "death_split", "params": {"split_into": ["雪吉拉", "企鵝王"]},
        "desc": "死亡時分裂為1隻雪吉拉與1隻企鵝王"
    },
    "白狼人": {
        "id": "lycanthrope", "region": "冰原雪域", "is_boss": True, "hp": 6200, "atk": 135, "mana": 80,
        "skill_type": "line_freeze_claw", "params": {"cast_time": 1.0, "dmg": 280, "freeze": 1.2},
        "desc": "吟唱1秒向直線揮出暴風雪爪擊，造成高額物理傷害並凍結目標1.2秒"
    },

    # --- Ch.5 廢棄礦坑 (21-25 關強化) ---
    "殭屍": {
        "id": "coolie_zombie", "region": "廢棄礦坑", "is_boss": False, "hp": 1850, "atk": 115, "mana": 60,
        "skill_type": "poison_spit", "params": {"hit_dmg": 160, "dot_dps": 75, "duration": 4.0},
        "desc": "噴出毒物對單位造成傷害，接下來中毒4秒受到持續傷害"
    },
    "礦山殭屍": {
        "id": "miner_zombie", "region": "廢棄礦坑", "is_boss": False, "hp": 2100, "atk": 125, "mana": 0,
        "skill_type": "death_zombie_frenzy", "params": {"radius": 1, "dps": 80, "as_buff": 0.30},
        "desc": "死後留下毒霧並強化周圍殭屍攻速"
    },
    "煉獄獵犬": {
        "id": "cerebes", "region": "廢棄礦坑", "is_boss": False, "hp": 2250, "atk": 145, "mana": 70,
        "skill_type": "aoe_as_buff", "params": {"radius": 2, "as_buff": 0.35, "duration": 4.0},
        "desc": "狼嚎提升周圍2格友軍35%攻速，持續4秒"
    },
    "火精靈": {
        "id": "firebomb", "region": "廢棄礦坑", "is_boss": False, "hp": 1750, "atk": 135, "mana": 0,
        "skill_type": "death_explode", "params": {"radius": 1, "dmg": 340},
        "desc": "死亡自爆對周圍1格造成高額火焰傷害"
    },
    "炎魔手臂": {
        "id": "zakum_arm", "region": "廢棄礦坑", "is_boss": False, "hp": 3400, "atk": 130, "mana": 65,
        "skill_type": "arm_disrupt", "params": {"dmg": 240, "stun": 1.0},
        "desc": "殘暴炎魔的手臂，施放拍擊暈眩與火柱灼燒"
    },
    "殘暴炎魔": {
        "id": "zakum", "region": "廢棄礦坑", "is_boss": True, "hp": 18000, "atk": 240, "mana": 90,
        "skill_type": "zakum_boss", "params": {"summons": ["炎魔手臂", "炎魔手臂", "炎魔手臂", "炎魔手臂"], "global_dmg": 580},
        "desc": "開戰自帶4隻炎魔手臂干擾戰場；手臂全破後本體施放地裂全圖重擊"
    },

    # --- Ch.6 天空之城 (26-30 關強化) ---
    "星光精靈": {
        "id": "star_pixie", "region": "天空之城", "is_boss": False, "hp": 2500, "atk": 185, "mana": 55,
        "skill_type": "snipe_farthest", "params": {"dmg": 380},
        "desc": "遠程星光彈點殺距離最遠的敵人"
    },
    "月光精靈": {
        "id": "lunar_pixie", "region": "天空之城", "is_boss": False, "hp": 2700, "atk": 170, "mana": 60,
        "skill_type": "heal_cut_curse", "params": {"dmg": 290, "heal_cut": 0.50, "duration": 4.0},
        "desc": "詛咒降低目標50%治療與護盾效果"
    },
    "日光精靈": {
        "id": "luster_pixie", "region": "天空之城", "is_boss": False, "hp": 2800, "atk": 150, "mana": 65,
        "skill_type": "heal_allies", "params": {"targets": 2, "heal": 550},
        "desc": "治療血量最低的2名友軍"
    },
    "紅獨角獅": {
        "id": "red_cellion", "region": "天空之城", "is_boss": False, "hp": 3200, "atk": 205, "mana": 65,
        "skill_type": "cone_burn", "params": {"dmg": 340, "burn_dps": 110, "duration": 3.0},
        "desc": "噴射火焰造成範圍灼燒"
    },
    "藍獨角獅": {
        "id": "blue_grupin", "region": "天空之城", "is_boss": False, "hp": 3300, "atk": 195, "mana": 65,
        "skill_type": "cone_as_slow", "params": {"dmg": 320, "as_slow": 0.40, "duration": 3.0},
        "desc": "吐出寒氣降低範圍目標攻速"
    },
    "艾利傑": {
        "id": "eliza", "region": "天空之城", "is_boss": True, "hp": 26000, "atk": 310, "mana": 85,
        "skill_type": "meteor_and_shield", "params": {"meteors": 3, "dmg": 620, "team_shield": 950},
        "desc": "召喚流星雨轟炸隨機3格並為全場友軍施加高額護盾"
    },

    # --- Ch.7 詛咒神殿 (31-35 關強化) ---
    "夜行蝙蝠": {
        "id": "malady", "region": "詛咒神殿", "is_boss": False, "hp": 3600, "atk": 255, "mana": 55,
        "skill_type": "dive_lifesteal", "params": {"dmg": 460, "lifesteal": 0.40},
        "desc": "突襲後排並附帶40%吸血"
    },
    "月牙牛魔王": {
        "id": "tauromacis", "region": "詛咒神殿", "is_boss": False, "hp": 4500, "atk": 265, "mana": 65,
        "skill_type": "aoe_cleave", "params": {"radius": 1, "dmg": 480},
        "desc": "揮舞巨斧對周圍1格造成橫掃傷害"
    },
    "長槍牛魔王": {
        "id": "taurospear", "region": "詛咒神殿", "is_boss": False, "hp": 4300, "atk": 285, "mana": 60,
        "skill_type": "line_thrust", "params": {"range": 2, "dmg": 520},
        "desc": "發動直線2格長槍突刺"
    },
    "巴洛古": {
        "id": "jr_balrog", "region": "詛咒神殿", "is_boss": False, "hp": 5200, "atk": 310, "mana": 70,
        "skill_type": "blood_claw", "params": {"radius": 1, "dmg": 600},
        "desc": "血爪：對周圍1格的單位造成高額傷害"
    },
    "地獄巴洛古": {
        "id": "crimson_balrog", "region": "詛咒神殿", "is_boss": True, "hp": 38000, "atk": 400, "mana": 85,
        "skill_type": "dark_matter_cluster", "params": {"dmg": 950},
        "desc": "朝我軍最多聚集的單位投射黑暗物質，對路徑上的敵人造成毀滅傷害"
    },

    # --- Ch.8 玩具城鐘塔 (36-40 關強化) ---
    "幽魂發條熊": {
        "id": "soul_teddy", "region": "玩具城鐘塔", "is_boss": False, "hp": 5400, "atk": 320, "mana": 55,
        "skill_type": "mana_slow", "params": {"dmg": 520, "mana_slow": 0.50, "duration": 3.0},
        "desc": "普攻與技能減緩目標50%魔力回復"
    },
    "怨靈發條熊": {
        "id": "master_soul_teddy", "region": "玩具城鐘塔", "is_boss": False, "hp": 5200, "atk": 360, "mana": 60,
        "skill_type": "blink_backline", "params": {"dmg": 620, "stun": 1.0},
        "desc": "開戰直接瞬移切入我方後排並附帶暈眩"
    },
    "維京": {
        "id": "gigantic_spirit_viking", "region": "玩具城鐘塔", "is_boss": False, "hp": 5800, "atk": 350, "mana": 65,
        "skill_type": "cannon_armor_shred", "params": {"dmg": 590, "armor_shred": 35},
        "desc": "遠程範圍砲擊並大幅削弱物理防禦"
    },
    "守門人": {
        "id": "gatekeeper", "region": "玩具城鐘塔", "is_boss": False, "hp": 7200, "atk": 320, "mana": 70,
        "skill_type": "magic_shield", "params": {"shield": 2200},
        "desc": "開戰獲得高額魔法護盾，護盾存在期間免疫控制"
    },
    "坦納托斯": {
        "id": "thanatos", "region": "玩具城鐘塔", "is_boss": False, "hp": 6800, "atk": 410, "mana": 70,
        "skill_type": "pct_hp_scythe", "params": {"base_dmg": 520, "max_hp_pct": 0.16},
        "desc": "揮舞死神鐮刀附帶目標16%最大生命額外傷害"
    },
    "拉圖斯": {
        "id": "papulatus", "region": "玩具城鐘塔", "is_boss": True, "hp": 56000, "atk": 520, "mana": 80,
        "skill_type": "time_bomb_enrage", "params": {"bombs": 2, "delay": 3.0, "bomb_dmg": 1150, "enrage_hp": 0.40, "enrage_as": 0.85},
        "desc": "在2名我軍頭上放置3秒定時炸彈引爆高額傷害；40%血以下暴走大幅加速"
    },

    # --- Ch.9 神木村龍之峽谷 (41-45 關強化) ---
    "紅翼飛龍": {
        "id": "red_wyvern", "region": "神木村", "is_boss": False, "hp": 7600, "atk": 430, "mana": 65,
        "skill_type": "wyvern_fire", "params": {"dmg": 720, "burn_dps": 180},
        "desc": "噴射火焰龍息造成範圍灼燒"
    },
    "藍翼飛龍": {
        "id": "blue_wyvern", "region": "神木村", "is_boss": False, "hp": 7800, "atk": 420, "mana": 65,
        "skill_type": "wyvern_ice", "params": {"dmg": 690, "slow": 0.45},
        "desc": "噴射寒冰龍息造成範圍緩速"
    },
    "黑翼飛龍": {
        "id": "dark_wyvern", "region": "神木村", "is_boss": False, "hp": 8100, "atk": 450, "mana": 65,
        "skill_type": "wyvern_dark", "params": {"dmg": 740, "def_shred": 40},
        "desc": "噴射暗黑龍息削弱目標雙防"
    },
    "化石龍": {
        "id": "skelegon", "region": "神木村", "is_boss": False, "hp": 9400, "atk": 490, "mana": 70,
        "skill_type": "bone_laser", "params": {"dmg": 880},
        "desc": "發射直線骨骸雷射貫穿路徑敵人"
    },
    "化石龍長老": {
        "id": "skelosaurus", "region": "神木村", "is_boss": False, "hp": 10500, "atk": 540, "mana": 75,
        "skill_type": "elder_aura_knockback", "params": {"atk_reduce": 0.25, "dmg": 860},
        "desc": "降低周圍1格敵人25%攻擊力並有機率擊退"
    },
    "闇黑龍王": {
        "id": "horntail", "region": "神木村", "is_boss": True, "hp": 85000, "atk": 680, "mana": 85,
        "skill_type": "horntail_tri_head", "params": {"confuse_sec": 2.5, "global_dmg": 1450},
        "desc": "左首誘惑我方最高攻單位混亂2.5秒，主首噴射全屏毀滅冰火吐息"
    },

    # --- Ch.10 時間神殿 (46-50 關終極強化) ---
    "追憶的祭司": {
        "id": "memory_monk", "region": "時間神殿", "is_boss": False, "hp": 11000, "atk": 550, "mana": 65,
        "skill_type": "aoe_heal", "params": {"heal": 1400},
        "desc": "群體回復周圍友軍大量生命值"
    },
    "後悔的祭司": {
        "id": "qualm_monk", "region": "時間神殿", "is_boss": False, "hp": 11500, "atk": 570, "mana": 65,
        "skill_type": "aoe_shield", "params": {"shield": 1800},
        "desc": "為周圍友軍施加高額魔法護盾"
    },
    "忘卻的祭司": {
        "id": "oblivion_monk", "region": "時間神殿", "is_boss": False, "hp": 12000, "atk": 590, "mana": 65,
        "skill_type": "aoe_cleanse", "params": {"dmg": 980},
        "desc": "解除友軍所有負面狀態並釋放神聖衝擊"
    },
    "追憶的守護隊長": {
        "id": "memory_guardian", "region": "時間神殿", "is_boss": False, "hp": 13500, "atk": 600, "mana": 70,
        "skill_type": "reflect_shield", "params": {"duration": 2.5, "reflect_pct": 0.45},
        "desc": "開啟2.5秒反傷護盾，反彈45%承受傷害"
    },
    "後悔的守護隊長": {
        "id": "qualm_guardian", "region": "時間神殿", "is_boss": False, "hp": 14500, "atk": 640, "mana": 70,
        "skill_type": "reflect_shield", "params": {"duration": 2.5, "reflect_pct": 0.55},
        "desc": "開啟2.5秒強化反傷護盾，反彈55%承受傷害"
    },
    "忘卻的守護隊長": {
        "id": "oblivion_guardian", "region": "時間神殿", "is_boss": False, "hp": 15500, "atk": 700, "mana": 70,
        "skill_type": "reflect_shield", "params": {"duration": 3.0, "reflect_pct": 0.65},
        "desc": "開啟3秒高階反傷護盾並免疫控制"
    },
    "賢者所羅門": {
        "id": "solomon", "region": "時間神殿", "is_boss": False, "hp": 16000, "atk": 660, "mana": 75,
        "skill_type": "statue_strike", "params": {"dmg": 1200},
        "desc": "皮卡啾召喚的左石像護衛，施放神殿雷擊"
    },
    "賢者萊克斯": {
        "id": "rex", "region": "時間神殿", "is_boss": False, "hp": 16000, "atk": 660, "mana": 75,
        "skill_type": "statue_strike", "params": {"dmg": 1200},
        "desc": "皮卡啾召喚的右石像護衛，施放神殿重擊"
    },
    "皮卡啾": {
        "id": "pink_bean", "region": "時間神殿", "is_boss": True, "hp": 140000, "atk": 880, "mana": 85,
        "skill_type": "pink_bean_boss", "params": {"summons": ["賢者所羅門", "賢者萊克斯"], "global_dmg": 2200},
        "desc": "開戰召喚所羅門與萊克斯石像；石像擊破後施放全圖音符轟炸並高速連擊"
    }
}

# ==========================================
# 2. 第 1～50 關 PVE 地區生態推進配置表
# ==========================================
PVE_STAGES = [
    # Ch.1 楓之島 (1-5)
    {"stage": 1, "region": "楓之島", "is_boss": False, "enemies": ["嫩寶", "嫩寶", "嫩寶"]},
    {"stage": 2, "region": "楓之島", "is_boss": False, "enemies": ["嫩寶", "嫩寶", "嫩寶", "藍寶", "藍寶"]},
    {"stage": 3, "region": "楓之島", "is_boss": False, "enemies": ["藍寶", "藍寶", "藍寶", "紅寶", "紅寶"]},
    {"stage": 4, "region": "楓之島", "is_boss": False, "enemies": ["嫩寶", "嫩寶", "藍寶", "藍寶", "藍寶", "紅寶", "紅寶", "紅寶"]},
    {"stage": 5, "region": "楓之島", "is_boss": True,  "enemies": ["蝸牛長老", "藍寶", "藍寶", "紅寶", "紅寶"]},

    # Ch.2 魔法森林 (6-10)
    {"stage": 6,  "region": "魔法森林", "is_boss": False, "enemies": ["綠水靈", "綠水靈", "綠水靈", "綠水靈", "木妖", "木妖"]},
    {"stage": 7,  "region": "魔法森林", "is_boss": False, "enemies": ["綠水靈", "綠水靈", "綠水靈", "木妖", "木妖", "木妖"]},
    {"stage": 8,  "region": "魔法森林", "is_boss": False, "enemies": ["木妖", "木妖", "斧木妖", "斧木妖", "綠水靈", "綠水靈", "綠水靈"]},
    {"stage": 9,  "region": "魔法森林", "is_boss": False, "enemies": ["斧木妖", "斧木妖", "斧木妖", "黑斧木妖", "黑斧木妖", "綠水靈", "綠水靈", "綠水靈"]},
    {"stage": 10, "region": "魔法森林", "is_boss": True,  "enemies": ["超級綠水靈", "黑斧木妖", "黑斧木妖", "綠水靈", "綠水靈"]},

    # Ch.3 弓箭手村＆奇幻村 (11-15)
    {"stage": 11, "region": "弓箭手村＆奇幻村", "is_boss": False, "enemies": ["肥肥", "肥肥", "肥肥", "菇菇寶貝", "菇菇寶貝", "菇菇寶貝"]},
    {"stage": 12, "region": "弓箭手村＆奇幻村", "is_boss": False, "enemies": ["肥肥", "肥肥", "鋼鐵肥肥", "鋼鐵肥肥", "菇菇寶貝", "菇菇寶貝"]},
    {"stage": 13, "region": "弓箭手村＆奇幻村", "is_boss": False, "enemies": ["鋼鐵肥肥", "鋼鐵肥肥", "刺菇菇", "刺菇菇", "刺菇菇", "殭屍菇菇", "殭屍菇菇"]},
    {"stage": 14, "region": "弓箭手村＆奇幻村", "is_boss": False, "enemies": ["鋼鐵肥肥", "鋼鐵肥肥", "鋼鐵肥肥", "刺菇菇", "刺菇菇", "殭屍菇菇", "殭屍菇菇", "殭屍菇菇"]},
    {"stage": 15, "region": "弓箭手村＆奇幻村", "is_boss": True,  "enemies": ["菇菇王", "殭屍菇菇", "殭屍菇菇", "殭屍菇菇", "刺菇菇", "刺菇菇"]},

    # Ch.4 冰原雪域 (16-20)
    {"stage": 16, "region": "冰原雪域", "is_boss": False, "enemies": ["小雪吉拉", "小雪吉拉", "小雪吉拉", "小雪吉拉", "企鵝王", "企鵝王"]},
    {"stage": 17, "region": "冰原雪域", "is_boss": False, "enemies": ["雪吉拉", "雪吉拉", "小雪吉拉", "小雪吉拉", "企鵝王", "企鵝王"]},
    {"stage": 18, "region": "冰原雪域", "is_boss": False, "enemies": ["雪吉拉與企鵝王", "雪吉拉與企鵝王", "企鵝王", "企鵝王", "企鵝王"]},
    {"stage": 19, "region": "冰原雪域", "is_boss": False, "enemies": ["雪吉拉與企鵝王", "雪吉拉與企鵝王", "雪吉拉與企鵝王", "雪吉拉", "雪吉拉"]},
    {"stage": 20, "region": "冰原雪域", "is_boss": True,  "enemies": ["白狼人", "雪吉拉與企鵝王", "雪吉拉與企鵝王", "企鵝王", "企鵝王"]},

    # Ch.5 廢棄礦坑 (21-25)
    {"stage": 21, "region": "廢棄礦坑", "is_boss": False, "enemies": ["殭屍", "殭屍", "殭屍", "殭屍", "礦山殭屍", "礦山殭屍"]},
    {"stage": 22, "region": "廢棄礦坑", "is_boss": False, "enemies": ["殭屍", "殭屍", "殭屍", "礦山殭屍", "礦山殭屍", "礦山殭屍"]},
    {"stage": 23, "region": "廢棄礦坑", "is_boss": False, "enemies": ["礦山殭屍", "礦山殭屍", "礦山殭屍", "煉獄獵犬", "煉獄獵犬", "火精靈", "火精靈"]},
    {"stage": 24, "region": "廢棄礦坑", "is_boss": False, "enemies": ["礦山殭屍", "礦山殭屍", "礦山殭屍", "煉獄獵犬", "煉獄獵犬", "煉獄獵犬", "火精靈", "火精靈"]},
    {"stage": 25, "region": "廢棄礦坑", "is_boss": True,  "enemies": ["殘暴炎魔", "煉獄獵犬", "煉獄獵犬", "礦山殭屍", "礦山殭屍"]},

    # Ch.6 天空之城 (26-30)
    {"stage": 26, "region": "天空之城", "is_boss": False, "enemies": ["星光精靈", "星光精靈", "星光精靈", "月光精靈", "月光精靈"]},
    {"stage": 27, "region": "天空之城", "is_boss": False, "enemies": ["星光精靈", "星光精靈", "月光精靈", "月光精靈", "日光精靈", "日光精靈"]},
    {"stage": 28, "region": "天空之城", "is_boss": False, "enemies": ["日光精靈", "日光精靈", "紅獨角獅", "紅獨角獅", "藍獨角獅", "藍獨角獅"]},
    {"stage": 29, "region": "天空之城", "is_boss": False, "enemies": ["紅獨角獅", "紅獨角獅", "紅獨角獅", "藍獨角獅", "藍獨角獅", "藍獨角獅", "日光精靈", "日光精靈"]},
    {"stage": 30, "region": "天空之城", "is_boss": True,  "enemies": ["艾利傑", "紅獨角獅", "紅獨角獅", "藍獨角獅", "藍獨角獅"]},

    # Ch.7 詛咒神殿 (31-35)
    {"stage": 31, "region": "詛咒神殿", "is_boss": False, "enemies": ["夜行蝙蝠", "夜行蝙蝠", "夜行蝙蝠", "月牙牛魔王", "月牙牛魔王", "月牙牛魔王"]},
    {"stage": 32, "region": "詛咒神殿", "is_boss": False, "enemies": ["月牙牛魔王", "月牙牛魔王", "長槍牛魔王", "長槍牛魔王", "長槍牛魔王", "夜行蝙蝠", "夜行蝙蝠"]},
    {"stage": 33, "region": "詛咒神殿", "is_boss": False, "enemies": ["巴洛古", "巴洛古", "長槍牛魔王", "長槍牛魔王", "長槍牛魔王", "月牙牛魔王", "月牙牛魔王"]},
    {"stage": 34, "region": "詛咒神殿", "is_boss": False, "enemies": ["巴洛古", "巴洛古", "巴洛古", "長槍牛魔王", "長槍牛魔王", "長槍牛魔王", "月牙牛魔王", "月牙牛魔王"]},
    {"stage": 35, "region": "詛咒神殿", "is_boss": True,  "enemies": ["地獄巴洛古", "巴洛古", "巴洛古", "長槍牛魔王", "長槍牛魔王"]},

    # Ch.8 玩具城鐘塔 (36-40)
    {"stage": 36, "region": "玩具城鐘塔", "is_boss": False, "enemies": ["幽魂發條熊", "幽魂發條熊", "幽魂發條熊", "幽魂發條熊", "維京", "維京"]},
    {"stage": 37, "region": "玩具城鐘塔", "is_boss": False, "enemies": ["守門人", "守門人", "幽魂發條熊", "幽魂發條熊", "維京", "維京", "維京"]},
    {"stage": 38, "region": "玩具城鐘塔", "is_boss": False, "enemies": ["守門人", "守門人", "怨靈發條熊", "怨靈發條熊", "維京", "維京", "維京"]},
    {"stage": 39, "region": "玩具城鐘塔", "is_boss": False, "enemies": ["守門人", "守門人", "守門人", "怨靈發條熊", "怨靈發條熊", "坦納托斯", "坦納托斯"]},
    {"stage": 40, "region": "玩具城鐘塔", "is_boss": True,  "enemies": ["拉圖斯", "守門人", "守門人", "坦納托斯", "坦納托斯"]},

    # Ch.9 神木村龍之峽谷 (41-45)
    {"stage": 41, "region": "神木村龍之峽谷", "is_boss": False, "enemies": ["紅翼飛龍", "紅翼飛龍", "紅翼飛龍", "藍翼飛龍", "藍翼飛龍", "藍翼飛龍"]},
    {"stage": 42, "region": "神木村龍之峽谷", "is_boss": False, "enemies": ["黑翼飛龍", "黑翼飛龍", "黑翼飛龍", "紅翼飛龍", "紅翼飛龍", "藍翼飛龍", "藍翼飛龍"]},
    {"stage": 43, "region": "神木村龍之峽谷", "is_boss": False, "enemies": ["化石龍", "化石龍", "化石龍", "黑翼飛龍", "黑翼飛龍", "黑翼飛龍"]},
    {"stage": 44, "region": "神木村龍之峽谷", "is_boss": False, "enemies": ["化石龍長老", "化石龍長老", "化石龍長老", "化石龍", "化石龍", "化石龍", "黑翼飛龍", "黑翼飛龍"]},
    {"stage": 45, "region": "神木村龍之峽谷", "is_boss": True,  "enemies": ["闇黑龍王", "化石龍長老", "化石龍長老", "化石龍", "化石龍"]},

    # Ch.10 時間神殿 (46-50)
    {"stage": 46, "region": "時間神殿", "is_boss": False, "enemies": ["追憶的祭司", "追憶的祭司", "追憶的祭司", "追憶的守護隊長", "追憶的守護隊長"]},
    {"stage": 47, "region": "時間神殿", "is_boss": False, "enemies": ["後悔的祭司", "後悔的祭司", "後悔的祭司", "後悔的守護隊長", "後悔的守護隊長", "後悔的守護隊長"]},
    {"stage": 48, "region": "時間神殿", "is_boss": False, "enemies": ["忘卻的祭司", "忘卻的祭司", "忘卻的祭司", "忘卻的守護隊長", "忘卻的守護隊長", "忘卻的守護隊長"]},
    {"stage": 49, "region": "時間神殿", "is_boss": False, "enemies": ["忘卻的守護隊長", "忘卻的守護隊長", "忘卻的守護隊長", "忘卻的守護隊長", "忘卻的祭司", "忘卻的祭司", "忘卻的祭司"]},
    {"stage": 50, "region": "時間神殿", "is_boss": True,  "enemies": ["皮卡啾", "忘卻的守護隊長", "忘卻的守護隊長"]}
]

def export_pve_json(filename="pve_data.json"):
    data = {"monsters": MONSTERS, "stages": PVE_STAGES}
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"✅ 已匯出 {filename}（共 {len(MONSTERS)} 種怪物、{len(PVE_STAGES)} 關）")

if __name__ == "__main__":
    export_pve_json()
