import math
import os
import random
import sys
import pygame

from maple_autochess_core import (
    AUGMENTS,
    AUGMENT_TRIGGER_ODDS,
    BASE_ITEMS,
    CHAMPIONS,
    CLASSES,
    CONSUMABLES,
    CRAFTED_ITEMS,
    FACTIONS,
    STAR_MULTIPLIERS,
    calculate_synergies,
)
from pve_monsters import MONSTERS, PVE_STAGES

# ==========================================
# 基本常數與視窗設定
# ==========================================
WIDTH, HEIGHT = 1280, 720
FPS = 60
ROWS, COLS = 8, 7

BG_COLOR = (15, 20, 35)
PANEL_COLOR = (22, 30, 52)
BORDER_COLOR = (55, 72, 112)
TEXT_COLOR = (238, 242, 255)
MUTED_COLOR = (148, 163, 184)
GOLD_COLOR = (245, 197, 66)

COST_COLORS = {
    1: (148, 163, 184),
    2: (34, 197, 94),
    3: (59, 130, 246),
    4: (168, 85, 247),
    5: (245, 158, 11),
}

FACTION_PALETTES = {
    "冒險家": ((239, 68, 68), (59, 130, 246), (253, 224, 71)),
    "皇家騎士團": ((234, 179, 8), (248, 250, 252), (56, 189, 248)),
    "英雄團": ((37, 99, 235), (203, 213, 225), (96, 165, 250)),
    "末日反抗軍": ((124, 58, 237), (249, 115, 22), (148, 163, 184)),
    "惡魔": ((153, 27, 27), (30, 27, 75), (244, 63, 94)),
    "超新星": ((6, 182, 212), (236, 72, 153), (253, 224, 71)),
    "雷普族": ((14, 165, 233), (224, 242, 254), (56, 189, 248)),
    "阿尼瑪": ((16, 185, 129), (254, 240, 138), (245, 158, 11)),
    "曉之陣": ((244, 114, 182), (30, 41, 59), (254, 205, 211)),
    "江湖": ((20, 184, 166), (15, 23, 42), (153, 246, 228)),
    "朋友世界": ((99, 102, 241), (49, 46, 129), (192, 132, 252)),
    "超越者": ((245, 158, 11), (226, 232, 240), (254, 240, 138)),
}

HAIR_PALETTE = [
    (30, 41, 59), (146, 64, 14), (245, 158, 11), (203, 213, 225),
    (126, 34, 206), (190, 18, 60), (3, 105, 161), (21, 128, 61),
]

LEVEL_XP = {3: 6, 4: 10, 5: 20, 6: 36, 7: 56, 8: 80, 9: 999}
SHOP_ODDS = {
    3: [75, 25, 0, 0, 0],
    4: [55, 30, 15, 0, 0],
    5: [45, 33, 20, 2, 0],
    6: [30, 40, 25, 5, 0],
    7: [19, 35, 35, 10, 1],
    8: [18, 25, 36, 18, 3],
    9: [10, 20, 30, 30, 10],
}


def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def load_chinese_font(size):
    candidates = [
        r"C:\Windows\Fonts\msjh.ttc",
        r"C:\Windows\Fonts\msjhbd.ttc",
        r"C:\Windows\Fonts\mingliu.ttc",
        "/System/Library/Fonts/PingFang.ttc",
    ]
    for path in candidates:
        if os.path.exists(path):
            return pygame.font.Font(path, size)
    return pygame.font.SysFont("microsoftjhenghei", size)


def wrap_text(font, text, max_width):
    lines = []
    cur = ""
    for ch in text:
        if font.size(cur + ch)[0] <= max_width:
            cur += ch
        else:
            lines.append(cur)
            cur = ch
    if cur:
        lines.append(cur)
    return lines


def get_item_def(item_id):
    if not item_id:
        return None
    return BASE_ITEMS.get(item_id) or CRAFTED_ITEMS.get(item_id) or CONSUMABLES.get(item_id)


def craft_pair(id_a, id_b):
    if id_a not in BASE_ITEMS or id_b not in BASE_ITEMS:
        return None
    key = "+".join(sorted([id_a, id_b]))
    return key if key in CRAFTED_ITEMS else None


class Unit:
    def __init__(self, uid, champ, star=1, row=6, col=3):
        self.uid = uid
        self.champ = champ
        self.star = star
        self.row = row
        self.col = col
        self.items = []

        self.team = "ally"
        self.x = float(col)
        self.y = float(row)
        self.max_hp = champ["hp"]
        self.cur_hp = champ["hp"]
        self.atk = champ["atk"]
        self.cur_mana = 0
        self.cd = 0.5
        self.anim_atk = 0.0
        self.hit_flash = 0.0
        self.recoil_x = 0.0
        self.recoil_y = 0.0
        self.range = 3.2 if any(c in ("法師", "射手", "狙擊手", "砲手", "學者", "靈能使") for c in champ["classes"]) else 1.35
        self.ist = {}
        self.as_bonus = 0.0
        self.ap_bonus = 0.0
        self.revived = False
        self.sec_timer = 0.0
        self.stun_timer = 0.0
        self.dot_timer = 0.0
        self.dot_dps = 0.0
        self.reflect_timer = 0.0
        self.reflect_pct = 0.0
        self.threshold_triggered = False
        self.death_triggered = False
        self.summoned_by = None


class MapleAutochessApp:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("新楓之谷 2.5D 自走棋 (Pygame 原型)")
        self.clock = pygame.time.Clock()

        self.font_xs = load_chinese_font(11)
        self.font_sm = load_chinese_font(13)
        self.font_md = load_chinese_font(16)
        self.font_lg = load_chinese_font(20)
        self.sprite_cache = {}

        self.tile_w = 68
        self.tile_h = 34
        self.origin_x = 650
        self.origin_y = 250

        self.mode = "PVE"
        self.round = 1
        self.pve_stage_info = PVE_STAGES[0]
        self.phase = "PREP"
        self.hp = 100
        self.gold = 10
        self.level = 3
        self.xp = 0
        self.next_uid = 1
        self.elapsed = 0.0
        self.show_recipe_modal = False
        self.augment_modal = None  # {"tier", "choices", "used_ids", "rerolls_left", "card_rects", "reroll_rects"}
        self.augments = []
        self.xp_cost = 4
        self.max_interest = 5
        self.bonus_team_size = 0
        self.free_rolls = 0

        self.shop = [None] * 5
        self.bench = [None] * 8
        self.board_units = []
        self.enemy_units = []
        self.combat_units = []
        self.effects = []
        self.projectiles = []
        self.slashes = []
        self.rings = []
        self.beams = []
        self.pillars = []
        self.zigzags = []
        self.arc_slashes = []
        self.particles = []
        self.shake_timer = 0.0
        self.shake_amp = 0
        self.item_bag = [None] * 12
        self.consumables = {"reforger": 0, "remover": 0, "duplicator_1g": 0, "duplicator_3g": 0, "duplicator_5g": 0}
        self.reforgers_earned = 0

        self.selected = None
        self.selected_item_idx = None
        self.selected_consumable = None
        self.dragging = None
        self.status_msg = "PVE：[D]刷新 [E]售出指到/選取角色 [I]合成表 | 消耗品疊加不佔格。"

        # UI 矩形
        self.btn_recipe_rect = pygame.Rect(1170, 54, 96, 26)
        self.cons_rects = {
            "reforger": pygame.Rect(1036, 84, 44, 30),
            "remover": pygame.Rect(1083, 84, 44, 30),
            "duplicator_1g": pygame.Rect(1130, 84, 44, 30),
            "duplicator_3g": pygame.Rect(1177, 84, 44, 30),
            "duplicator_5g": pygame.Rect(1224, 84, 44, 30),
        }
        self.item_rects = [pygame.Rect(1038 + (i % 4) * 58, 124 + (i // 4) * 54, 52, 48) for i in range(12)]
        self.btn_xp_rect = pygame.Rect(285, 608, 124, 38)
        self.btn_roll_rect = pygame.Rect(285, 654, 124, 38)
        self.shop_rects = [pygame.Rect(418 + i * 120, 608, 114, 84) for i in range(5)]
        self.bench_rects = [pygame.Rect(285 + i * 91, 536, 86, 54) for i in range(8)]
        self.hud_rect = pygame.Rect(1030, 540, 236, 62)
        self.btn_fight_rect = pygame.Rect(1030, 608, 236, 84)

        # 開局贈送 2 件散件 + 1 個重鑄器 + 1 個消磁器 + 1 個 1G 複製器測試
        base_keys = list(BASE_ITEMS.keys())
        self.add_item_to_bag(random.choice(base_keys))
        self.add_item_to_bag(random.choice(base_keys))
        self.add_item_to_bag("reforger")
        self.add_item_to_bag("remover")
        self.add_item_to_bag("duplicator_1g")

        self.generate_enemies()
        self.refresh_shop(free=True)
        if self.round in (1, 11, 21):
            self.trigger_augment_choice()
        self.trigger_augment_choice()

    def add_item_to_bag(self, item_id):
        if item_id == "reforger":
            if self.reforgers_earned >= 5:
                return False
            self.consumables["reforger"] += 1
            self.reforgers_earned += 1
            return True
        if item_id == "remover":
            self.consumables["remover"] += 1
            return True
        if item_id in ("duplicator_1g", "duplicator_3g", "duplicator_5g"):
            self.consumables[item_id] += 1
            return True
        for i, v in enumerate(self.item_bag):
            if v is None:
                self.item_bag[i] = item_id
                return True
        return False

    def apply_consumable_to_unit(self, cons_id, unit):
        if not cons_id or not unit or self.consumables.get(cons_id, 0) <= 0:
            return
        if cons_id in ("duplicator_1g", "duplicator_3g", "duplicator_5g"):
            max_cost = 1 if cons_id == "duplicator_1g" else (3 if cons_id == "duplicator_3g" else 5)
            cname = CONSUMABLES[cons_id]["name"]
            if unit.champ["cost"] > max_cost:
                self.status_msg = f"{cname}只能對「1～{max_cost} 費角色」使用！（{unit.champ['name']} 為 {unit.champ['cost']} 費）"
                return
            empty_idx = next((i for i, u in enumerate(self.bench) if u is None), None)
            same_cnt = sum(1 for u in (self.board_units + [x for x in self.bench if x]) if u.champ["id"] == unit.champ["id"] and u.star == unit.star)
            if empty_idx is None and same_cnt < 2:
                self.status_msg = "備戰席已滿且無法立即合成，無法複製！"
                return
            clone = Unit(self.next_uid, unit.champ, star=unit.star)
            self.next_uid += 1
            if empty_idx is not None:
                self.bench[empty_idx] = clone
            else:
                self.board_units.append(clone)
            self.consumables[cons_id] -= 1
            self.selected_consumable = None
            self.status_msg = f"🧬 {cname}生效！已複製 {unit.champ['name']} ({unit.star}★)！"
            self.try_auto_merge()
            return
        if not unit.items:
            self.status_msg = f"{unit.champ['name']} 身上沒有穿戴任何裝備！"
            return
        empty_slots = sum(1 for x in self.item_bag if x is None)
        if empty_slots < len(unit.items):
            self.status_msg = f"裝備欄空位不足（需要 {len(unit.items)} 格）！"
            return

        if cons_id == "reforger":
            base_keys = list(BASE_ITEMS.keys())
            crafted_keys = list(CRAFTED_ITEMS.keys())
            new_items = []
            for old_id in unit.items:
                pool = base_keys if old_id in BASE_ITEMS else crafted_keys
                cands = [k for k in pool if k != old_id]
                new_items.append(random.choice(cands))
            unit.items = []
            for nid in new_items:
                self.add_item_to_bag(nid)
            self.consumables["reforger"] -= 1
            self.selected_consumable = None
            self.status_msg = f"重鑄器生效！{unit.champ['name']} 全部裝備已重鑄並掉落回裝備欄。"
        elif cons_id == "remover":
            for old_id in unit.items:
                self.add_item_to_bag(old_id)
            unit.items = []
            self.consumables["remover"] -= 1
            self.selected_consumable = None
            self.status_msg = f"消磁器生效！已將 {unit.champ['name']} 身上裝備拔除放回裝備欄。"

    def equip_item_on_unit(self, bag_idx, unit):
        item_id = self.item_bag[bag_idx]
        if not item_id or not unit:
            return
        if item_id == "reforger":
            if not unit.items:
                self.status_msg = f"{unit.champ['name']} 身上沒有裝備可以重鑄！"
                return
            base_keys = list(BASE_ITEMS.keys())
            crafted_keys = list(CRAFTED_ITEMS.keys())
            new_items = []
            for old_id in unit.items:
                pool = base_keys if old_id in BASE_ITEMS else crafted_keys
                cands = [k for k in pool if k != old_id]
                new_items.append(random.choice(cands))
            unit.items = new_items
            self.item_bag[bag_idx] = None
            self.selected_item_idx = None
            self.status_msg = f"重鑄完成！{unit.champ['name']} 獲得：{', '.join(get_item_def(i)['name'] for i in new_items)}"
            return

        if item_id in BASE_ITEMS:
            for idx, existing in enumerate(unit.items):
                if existing in BASE_ITEMS:
                    crafted = craft_pair(item_id, existing)
                    if crafted:
                        unit.items[idx] = crafted
                        self.item_bag[bag_idx] = None
                        self.selected_item_idx = None
                        self.status_msg = f"⚒️ {unit.champ['name']} 合成成裝：【{get_item_def(crafted)['name']}】！"
                        return

        if len(unit.items) >= 3:
            self.status_msg = f"{unit.champ['name']} 已穿戴滿 3 件裝備！"
            return
        unit.items.append(item_id)
        self.item_bag[bag_idx] = None
        self.selected_item_idx = None
        self.status_msg = f"{unit.champ['name']} 裝備了【{get_item_def(item_id)['name']}】"

    def aggregate_item_stats(self, unit):
        tot = {}
        for iid in unit.items:
            d = get_item_def(iid)
            if d and "stats" in d:
                for k, v in d["stats"].items():
                    tot[k] = tot.get(k, 0) + v
        return tot

    def get_16bit_sprite(self, champ, size=36, flip_x=False):
        key = (champ["id"], size, flip_x)
        if key in self.sprite_cache:
            return self.sprite_cache[key]

        surf = pygame.Surface((16, 16), pygame.SRCALPHA)
        primary, secondary, trim = FACTION_PALETTES.get(champ["faction"], FACTION_PALETTES["冒險家"])
        h = sum(ord(ch) * (i + 1) for i, ch in enumerate(champ["id"]))
        hair = HAIR_PALETTE[h % len(HAIR_PALETTE)]
        skin = (253, 230, 138)
        cls = champ["classes"][0] if champ["classes"] else "鬥士"

        def px(x, y, w, h2, col):
            pygame.draw.rect(surf, col, (x, y, w, h2))

        if champ.get("is_monster"):
            mid = champ["id"]
            if "snail" in mid or mid == "mano":
                shell = (59, 130, 246) if mid == "blue_snail" else ((239, 68, 68) if mid == "red_snail" else ((234, 179, 8) if mid == "mano" else (34, 197, 94)))
                px(3, 10, 10, 4, (253, 230, 138)); px(4, 4, 8, 6, shell); px(6, 5, 4, 4, (254, 240, 138))
                px(12, 8, 2, 2, (253, 230, 138)); px(13, 7, 1, 1, (15, 23, 42)); px(11, 7, 1, 1, (15, 23, 42))
                if mid == "mano":
                    px(5, 2, 6, 2, (250, 204, 21)); px(7, 1, 2, 1, (239, 68, 68))
            elif "slime" in mid:
                col = (22, 163, 74) if mid == "king_slime" else (74, 222, 128)
                px(3, 6, 10, 8, col); px(5, 4, 6, 3, col); px(6, 3, 2, 1, (134, 239, 172))
                px(5, 8, 2, 2, (15, 23, 42)); px(9, 8, 2, 2, (15, 23, 42))
                if mid == "king_slime":
                    px(5, 1, 6, 2, (250, 204, 21)); px(7, 2, 2, 1, (239, 68, 68))
            elif "mushroom" in mid or mid == "mushmom":
                cap = (21, 128, 61) if mid == "horny_mushroom" else ((148, 163, 184) if mid == "zombie_mushroom" else ((236, 72, 153) if mid == "mushmom" else (249, 115, 22)))
                px(2, 4, 12, 5, cap); px(4, 2, 8, 3, cap)
                px(5, 4, 2, 2, (255, 255, 255)); px(9, 5, 2, 2, (255, 255, 255))
                px(4, 9, 8, 5, (254, 243, 199)); px(6, 10, 1, 2, (15, 23, 42)); px(9, 10, 1, 2, (15, 23, 42))
                if mid == "horny_mushroom":
                    px(3, 1, 2, 2, (253, 224, 71)); px(11, 1, 2, 2, (253, 224, 71))
                if mid == "zombie_mushroom":
                    px(7, 6, 2, 4, (168, 85, 247))
                if mid == "mushmom":
                    px(5, 1, 6, 1, (250, 204, 21))
            elif "stump" in mid:
                bark = (63, 46, 33) if mid == "dark_axe_stump" else (120, 53, 15)
                px(4, 3, 8, 11, bark); px(3, 2, 10, 3, (20, 83, 45) if mid == "dark_axe_stump" else (22, 163, 74))
                px(5, 7, 2, 2, (239, 68, 68)); px(9, 7, 2, 2, (239, 68, 68))
                if "axe" in mid:
                    px(12, 4, 2, 5, (153, 27, 27) if mid == "dark_axe_stump" else (203, 213, 225))
            elif "pig" in mid or "hog" in mid:
                body = (100, 116, 139) if mid == "iron_hog" else (251, 113, 133)
                px(3, 6, 10, 6, body); px(11, 7, 3, 3, (148, 163, 184) if mid == "iron_hog" else (244, 63, 94))
                px(5, 7, 1, 1, (15, 23, 42)); px(4, 12, 2, 2, (190, 18, 60)); px(9, 12, 2, 2, (190, 18, 60))
            elif mid in ("jr_yeti", "yeti", "pepe", "yeti_and_pepe"):
                if mid == "pepe":
                    px(4, 3, 8, 11, (56, 189, 248)); px(5, 5, 6, 7, (248, 250, 252))
                    px(5, 1, 6, 2, (250, 204, 21)); px(7, 7, 2, 2, (249, 115, 22))
                else:
                    px(3, 4, 10, 10, (248, 250, 252)); px(5, 6, 6, 4, (147, 197, 253))
                    px(4, 2, 2, 2, (203, 213, 225)); px(10, 2, 2, 2, (203, 213, 225))
                    if mid == "yeti_and_pepe":
                        px(5, 0, 6, 4, (56, 189, 248)); px(6, 0, 4, 1, (250, 204, 21))
            elif mid == "lycanthrope":
                px(4, 2, 8, 12, (226, 232, 240)); px(3, 4, 10, 6, (203, 213, 225))
                px(5, 4, 2, 1, (239, 68, 68)); px(9, 4, 2, 1, (239, 68, 68))
                px(2, 8, 2, 3, (56, 189, 248)); px(12, 8, 2, 3, (56, 189, 248))
            elif mid in ("coolie_zombie", "miner_zombie"):
                px(5, 4, 6, 10, (134, 239, 172)); px(5, 8, 6, 6, (51, 65, 85))
                px(6, 5, 1, 1, (239, 68, 68)); px(9, 5, 1, 1, (239, 68, 68))
                if mid == "coolie_zombie":
                    px(3, 2, 10, 2, (146, 64, 14)); px(7, 4, 2, 3, (250, 204, 21))
                else:
                    px(4, 2, 8, 2, (234, 179, 8)); px(12, 6, 2, 5, (148, 163, 184))
            elif mid == "cerebes":
                px(3, 5, 10, 7, (153, 27, 27)); px(10, 4, 4, 4, (249, 115, 22))
            elif mid == "firebomb":
                px(5, 2, 6, 2, (254, 240, 138)); px(4, 4, 8, 8, (249, 115, 22)); px(5, 6, 6, 5, (239, 68, 68))
            elif "zakum" in mid:
                px(3, 3, 10, 10, (120, 53, 15)); px(5, 5, 6, 6, (245, 158, 11))
                px(1, 5, 2, 6, (180, 83, 9)); px(13, 5, 2, 6, (180, 83, 9))
            elif "pixie" in mid:
                body = (250, 204, 21) if mid == "star_pixie" else ((168, 85, 247) if mid == "lunar_pixie" else (251, 146, 60))
                px(5, 3, 6, 8, body); px(4, 5, 8, 4, (254, 249, 195)); px(3, 2, 10, 2, body)
            elif mid in ("red_cellion", "blue_grupin", "eliza"):
                fur = (239, 68, 68) if mid == "red_cellion" else ((59, 130, 246) if mid == "blue_grupin" else (192, 132, 252))
                px(3, 5, 10, 7, fur); px(4, 3, 6, 4, (254, 243, 199)); px(6, 1, 2, 2, (250, 204, 21))
            elif mid == "malady":
                px(5, 4, 6, 8, (126, 34, 206)); px(3, 3, 10, 2, (76, 29, 149)); px(2, 6, 3, 4, (30, 27, 75)); px(11, 6, 3, 4, (30, 27, 75))
            elif mid in ("tauromacis", "taurospear"):
                px(4, 4, 8, 10, (146, 64, 14)); px(2, 2, 2, 3, (248, 250, 252)); px(12, 2, 2, 3, (248, 250, 252))
            elif "balrog" in mid:
                body = (185, 28, 28) if mid == "crimson_balrog" else (76, 29, 149)
                px(4, 4, 8, 9, body); px(2, 2, 2, 3, (250, 204, 21)); px(12, 2, 2, 3, (250, 204, 21))
                px(1, 5, 3, 6, (30, 27, 75)); px(12, 5, 3, 6, (30, 27, 75))
            elif "teddy" in mid:
                fur = (109, 40, 217) if mid == "master_soul_teddy" else (180, 83, 9)
                px(4, 4, 8, 9, fur); px(3, 2, 3, 3, fur); px(10, 2, 3, 3, fur); px(7, 1, 2, 3, (250, 204, 21))
            elif mid == "gigantic_spirit_viking":
                px(4, 4, 8, 9, (14, 165, 233)); px(3, 2, 10, 3, (71, 85, 105)); px(2, 1, 2, 2, (248, 250, 252)); px(12, 1, 2, 2, (248, 250, 252))
            elif mid in ("gatekeeper", "thanatos"):
                arm = (49, 46, 129) if mid == "thanatos" else (59, 130, 246)
                px(4, 3, 8, 11, arm); px(5, 5, 6, 3, (15, 23, 42))
            elif mid == "papulatus":
                px(3, 3, 10, 10, (59, 130, 246)); px(5, 5, 6, 6, (253, 224, 71)); px(7, 6, 2, 3, (15, 23, 42))
            elif "wyvern" in mid:
                sc = (220, 38, 38) if mid == "red_wyvern" else ((37, 99, 235) if mid == "blue_wyvern" else (30, 41, 59))
                px(4, 4, 8, 8, sc); px(1, 3, 3, 5, sc); px(12, 3, 3, 5, sc)
            elif mid in ("skelegon", "skelosaurus"):
                px(4, 3, 8, 10, (226, 232, 240)); px(5, 6, 6, 4, (148, 163, 184))
            elif mid == "horntail":
                px(4, 5, 8, 9, (49, 46, 129)); px(2, 2, 3, 4, (79, 70, 229)); px(6, 1, 4, 5, (67, 56, 202)); px(11, 2, 3, 4, (79, 70, 229))
            elif "monk" in mid or "guardian" in mid:
                robe = (13, 148, 136) if "memory" in mid else ((190, 18, 60) if "qualm" in mid else (51, 65, 85))
                px(4, 3, 8, 11, robe); px(5, 4, 6, 4, (253, 230, 138))
            elif mid in ("pink_bean", "solomon", "rex"):
                col = (244, 114, 182) if mid == "pink_bean" else (148, 163, 184)
                px(3, 4, 10, 9, col); px(5, 2, 6, 3, col)
                if mid == "pink_bean":
                    px(6, 1, 4, 2, (253, 224, 71))
            else:
                px(3, 4, 10, 8, (16, 185, 129)); px(5, 6, 2, 2, (254, 240, 138)); px(9, 6, 2, 2, (254, 240, 138))
            if flip_x:
                surf = pygame.transform.flip(surf, True, False)
            scaled = pygame.transform.scale(surf, (size, size))
            self.sprite_cache[key] = scaled
            return scaled

        if champ["faction"] == "惡魔":
            px(2, 6, 2, 5, (76, 5, 25)); px(12, 6, 2, 5, (76, 5, 25))
            px(1, 5, 1, 3, (225, 29, 72)); px(14, 5, 1, 3, (225, 29, 72))
        elif champ["cost"] >= 4 or cls in ("法師", "靈能使"):
            px(4, 8, 8, 5, secondary)
        if champ["faction"] == "惡魔":
            px(4, 1, 1, 2, (244, 63, 94)); px(11, 1, 1, 2, (244, 63, 94))
        elif champ["faction"] in ("阿尼瑪", "雷普族") or champ["id"] == "mercedes":
            px(3, 3, 1, 2, skin); px(12, 3, 1, 2, skin)
        if cls in ("法師", "學者"):
            px(5, 1, 6, 2, primary); px(4, 2, 8, 1, trim)
        elif champ["cost"] == 5:
            px(5, 1, 6, 1, (250, 204, 21))

        px(5, 2, 6, 3, hair); px(5, 4, 6, 4, skin)
        px(4, 3, 1, 3, hair); px(11, 3, 1, 3, hair)
        px(6, 5, 1, 1, (15, 23, 42)); px(9, 5, 1, 1, (15, 23, 42))
        px(5, 8, 6, 4, primary); px(6, 8, 4, 2, secondary); px(5, 11, 6, 1, trim)
        px(4, 8, 1, 3, skin); px(11, 8, 1, 3, skin)
        px(5, 12, 2, 3, (51, 65, 85)); px(9, 12, 2, 3, (51, 65, 85))

        if cls in ("決鬥者", "護衛", "先鋒", "殺戮者"):
            px(12, 3, 1, 6, (226, 232, 240)); px(11, 8, 3, 1, (250, 204, 21))
        elif cls in ("法師", "學者", "靈能使", "召喚師"):
            px(12, 4, 1, 8, (146, 64, 14)); px(11, 3, 3, 2, trim)
        elif cls in ("射手", "狙擊手"):
            px(12, 4, 1, 6, (217, 119, 6)); px(13, 5, 1, 4, (254, 240, 138))
        elif cls == "砲手":
            px(11, 7, 4, 2, (71, 85, 105)); px(14, 7, 1, 2, (249, 115, 22))
        elif cls == "刺客":
            px(12, 6, 2, 1, (203, 213, 225)); px(2, 7, 2, 1, (203, 213, 225))
        elif cls == "鬥士":
            px(11, 8, 2, 2, (245, 158, 11)); px(3, 8, 2, 2, (245, 158, 11))

        if flip_x:
            surf = pygame.transform.flip(surf, True, False)
        scaled = pygame.transform.scale(surf, (size, size))
        self.sprite_cache[key] = scaled
        return scaled

    def grid_to_screen(self, row, col):
        cx = col - (COLS - 1) / 2.0
        cy = row - (ROWS - 1) / 2.0
        sx = self.origin_x + (cx - cy) * (self.tile_w * 0.56)
        sy = self.origin_y + (cx + cy) * (self.tile_h * 0.56)
        return sx, sy

    def screen_to_grid(self, sx, sy):
        best = None
        best_dist = 999.0
        for r in range(ROWS):
            for c in range(COLS):
                px, py = self.grid_to_screen(r, c)
                dx = abs(sx - px) / (self.tile_w * 0.56)
                dy = abs(sy - py) / (self.tile_h * 0.56)
                d = dx + dy
                if d < 1.0 and d < best_dist:
                    best_dist = d
                    best = (r, c)
        return best

    def roll_cost_tier(self):
        odds = SHOP_ODDS.get(min(9, self.level), SHOP_ODDS[9])
        r = random.uniform(0, 100)
        for idx, prob in enumerate(odds):
            if r < prob:
                return idx + 1
            r -= prob
        return 1

    def trigger_augment_choice(self):
        odds = AUGMENT_TRIGGER_ODDS.get(self.round, AUGMENT_TRIGGER_ODDS[1])
        r = random.uniform(0, 100)
        if r < odds["銀階"]:
            tier = "銀階"
        elif r < odds["銀階"] + odds["金階"]:
            tier = "金階"
        else:
            tier = "稜鏡階"
        pool = list(AUGMENTS[tier])
        random.shuffle(pool)
        choices = pool[:3]
        card_rects = [pygame.Rect(160 + i * 330, 170, 300, 340) for i in range(3)]
        reroll_rects = [pygame.Rect(160 + i * 330 + 60, 455, 180, 38) for i in range(3)]
        self.augment_modal = {
            "tier": tier,
            "choices": choices,
            "used_ids": {a["id"] for a in choices},
            "rerolls_left": 2,
            "card_rects": card_rects,
            "reroll_rects": reroll_rects,
        }

    def apply_augment(self, aug, tier):
        self.augments.append((tier, aug))
        aid = aug["id"]
        if aid in ("silver_maple_fund",):
            self.gold += 10
            self.max_interest += 1
        elif aid in ("silver_free_reroll",):
            self.free_rolls += 6
            self.gold += 2
        elif aid in ("gold_rich_get_richer",):
            self.gold += 15
            self.max_interest = max(self.max_interest, 7)
        elif aid in ("gold_team_size_1",):
            self.bonus_team_size += 1
            self.gold += 4
        elif aid in ("prismatic_windfall",):
            self.gold += 32
            self.gain_xp(8)
        elif aid in ("prismatic_hyper_burn",):
            self.xp_cost = 2
            self.gain_xp(12)
        elif aid in ("prismatic_maple_tycoon",):
            self.gold += 24
            self.max_interest = max(self.max_interest, 10)
        elif aid in ("prismatic_team_size_2",):
            self.bonus_team_size += 2
        elif aid in ("prismatic_violet_cube",):
            self.free_rolls += 8
        elif aid in ("silver_60_scroll",):
            for _ in range(2):
                self.add_item_to_bag(random.choice(list(BASE_ITEMS.keys())))
            self.gold += 3
        elif aid in ("gold_cursed_scroll",):
            self.add_item_to_bag(random.choice(list(CRAFTED_ITEMS.keys())))
            self.gold += 6
            self.hp = max(1, self.hp - 15)
        elif aid in ("prismatic_golden_apple",):
            self.gold += 15
            for _ in range(2):
                self.add_item_to_bag(random.choice(list(CRAFTED_ITEMS.keys())))
        else:
            self.gold += 4
        self.status_msg = f"已選擇 [{tier}] 符文：{aug['name']}！"

    def draw_augment_overlay(self):
        m = self.augment_modal
        if not m:
            return
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((5, 8, 18, 225))
        self.screen.blit(overlay, (0, 0))
        title = f"✨ 第 {self.round} 關・{m['tier']}符文三選一（剩餘單卡重抽：{m['rerolls_left']} 次）"
        self.screen.blit(self.font_lg.render(title, True, GOLD_COLOR), (300, 105))
        tier_col = (184, 196, 217) if m["tier"] == "銀階" else (GOLD_COLOR if m["tier"] == "金階" else (192, 132, 252))

        for i, aug in enumerate(m["choices"]):
            r = m["card_rects"][i]
            pygame.draw.rect(self.screen, (22, 30, 52), r, border_radius=12)
            pygame.draw.rect(self.screen, tier_col, r, 2, border_radius=12)
            self.screen.blit(self.font_xs.render(f"[{m['tier']}] {aug['category']}", True, MUTED_COLOR), (r.x + 16, r.y + 16))
            self.screen.blit(self.font_md.render(aug["name"], True, GOLD_COLOR), (r.x + 16, r.y + 42))
            for li, line in enumerate(wrap_text(self.font_sm, aug["desc"], 264)):
                self.screen.blit(self.font_sm.render(line, True, TEXT_COLOR), (r.x + 16, r.y + 82 + li * 20))

            rr = m["reroll_rects"][i]
            btn_col = (180, 83, 9) if m["rerolls_left"] > 0 else (71, 85, 105)
            pygame.draw.rect(self.screen, btn_col, rr, border_radius=8)
            self.screen.blit(self.font_sm.render(f"🔄 重抽此張 ({m['rerolls_left']})", True, TEXT_COLOR), (rr.x + 28, rr.y + 9))

    def refresh_shop(self, free=False):
        if self.phase != "PREP" and not free:
            return
        if not free:
            if self.free_rolls > 0:
                self.free_rolls -= 1
            elif self.gold < 2:
                self.status_msg = "金幣不足 2G，無法刷新商店！"
                return
            else:
                self.gold -= 2
        for i in range(5):
            cost = self.roll_cost_tier()
            pool = [c for c in CHAMPIONS if c["cost"] == cost]
            self.shop[i] = random.choice(pool) if pool else CHAMPIONS[0]

    def buy_xp(self):
        if self.phase != "PREP" or self.level >= 9 or self.gold < 4:
            return
        self.gold -= 4
        self.gain_xp(4)

    def gain_xp(self, amount):
        self.xp += amount
        while self.level < 9 and self.xp >= LEVEL_XP[self.level]:
            self.xp -= LEVEL_XP[self.level]
            self.level += 1
            self.status_msg = f"升級至 Lv.{self.level}！最大上場人數：{self.level}"

    def get_upgrade_ready_map(self):
        counts = {}
        for u in self.board_units + [x for x in self.bench if x]:
            if u.star >= 4:
                continue
            k = (u.champ["id"], u.star)
            counts[k] = counts.get(k, 0) + 1
        return counts

    def will_shop_card_upgrade(self, champ):
        counts = self.get_upgrade_ready_map()
        star, carry = 1, 1
        while star < 4:
            if counts.get((champ["id"], star), 0) + carry >= 3:
                star += 1
                carry = 1
            else:
                break
        return star if star > 1 else 0

    def get_shop_upgradeable_map(self):
        mp = {}
        for c in self.shop:
            if not c:
                continue
            up_star = self.will_shop_card_upgrade(c)
            if up_star > 0:
                mp[c["id"]] = max(mp.get(c["id"], 0), up_star)
        return mp

    def sell_hovered_or_selected(self, mouse_pos):
        if self.phase != "PREP":
            return
        for i, r in enumerate(self.bench_rects):
            if r.collidepoint(mouse_pos) and self.bench[i]:
                u = self.bench[i]
                self.bench[i] = None
                self._refund_unit(u)
                return
        cell = self.screen_to_grid(*mouse_pos)
        if cell:
            u = next((x for x in self.board_units if x.row == cell[0] and x.col == cell[1]), None)
            if u:
                self.board_units.remove(u)
                self._refund_unit(u)
                return
        if self.selected:
            if self.selected[0] == "bench" and self.bench[self.selected[1]]:
                u = self.bench[self.selected[1]]
                self.bench[self.selected[1]] = None
                self._refund_unit(u)
            elif self.selected[0] == "board":
                u = next((x for x in self.board_units if x.uid == self.selected[1]), None)
                if u:
                    self.board_units.remove(u)
                    self._refund_unit(u)
            self.selected = None

    def _refund_unit(self, u):
        refund = u.champ["cost"] * (3 ** (u.star - 1))
        self.gold += refund
        for iid in u.items:
            self.add_item_to_bag(iid)
        if self.selected and self.selected[1] == u.uid:
            self.selected = None
        self.status_msg = f"出售 {u.champ['name']} ({u.star}★) 獲得 {refund}G"

    def try_auto_merge(self):
        merged = True
        while merged:
            merged = False
            all_items = []
            for u in self.board_units:
                all_items.append(("board", u))
            for idx, u in enumerate(self.bench):
                if u:
                    all_items.append(("bench", idx, u))

            groups = {}
            for item in all_items:
                u = item[-1]
                if u.star >= 4:
                    continue
                key = (u.champ["id"], u.star)
                groups.setdefault(key, []).append(item)

            for items in groups.values():
                if len(items) >= 3:
                    items.sort(key=lambda x: 0 if x[0] == "board" else 1)
                    target_u = items[0][-1]
                    target_u.star += 1
                    comb = list(target_u.items)
                    for rem in items[1:3]:
                        comb.extend(rem[-1].items)
                        if rem[0] == "board":
                            self.board_units.remove(rem[1])
                        else:
                            self.bench[rem[1]] = None
                    target_u.items = comb[:3]
                    for extra in comb[3:]:
                        self.add_item_to_bag(extra)
                    self.status_msg = f"★ {target_u.champ['name']} 自動合成為 {target_u.star} 星！"
                    merged = True
                    break

    def buy_shop_slot(self, idx):
        if self.phase != "PREP":
            return
        champ = self.shop[idx]
        if not champ:
            return
        if self.gold < champ["cost"]:
            self.status_msg = "金幣不足！"
            return
        empty_idx = next((i for i, u in enumerate(self.bench) if u is None), None)
        if empty_idx is None:
            self.status_msg = "備戰席已滿！"
            return
        self.gold -= champ["cost"]
        self.shop[idx] = None
        unit = Unit(self.next_uid, champ, star=1)
        self.next_uid += 1
        self.bench[empty_idx] = unit
        self.try_auto_merge()

    def make_monster_champ(self, name):
        m = MONSTERS.get(name)
        if not m:
            return None
        return {
            "id": m["id"],
            "name": name,
            "cost": 5 if m["is_boss"] else 1,
            "faction": "Boss",
            "classes": ["首領" if m["is_boss"] else "怪物"],
            "hp": m["hp"],
            "atk": m["atk"],
            "mana": m.get("mana", 0),
            "skill": "無技能" if m["skill_type"] == "none" else f"{name}技能",
            "skill_desc": m["desc"],
            "is_monster": True,
            "is_boss": m["is_boss"],
            "skill_type": m["skill_type"],
            "params": m.get("params", {}),
        }

    def generate_enemies(self):
        self.enemy_units = []
        stage_idx = min(len(PVE_STAGES) - 1, self.round - 1)
        stage_info = PVE_STAGES[stage_idx]
        self.pve_stage_info = stage_info
        slots = [(1, 3), (2, 2), (2, 4), (2, 1), (2, 5), (1, 1), (1, 5), (2, 3), (1, 2), (1, 4)]
        for idx, m_name in enumerate(stage_info["enemies"]):
            mc = self.make_monster_champ(m_name)
            if not mc:
                continue
            r, c = slots[idx % len(slots)]
            star = 2 if (idx == 0 and stage_info["is_boss"]) else 1
            self.enemy_units.append(Unit(9000 + idx, mc, star=star, row=r, col=c))

    def get_star_hp(self, champ, star):
        m = STAR_MULTIPLIERS["hp"][min(3, max(0, star - 1))]
        return int(round(champ["hp"] * m))

    def get_star_atk(self, champ, star):
        m = STAR_MULTIPLIERS["atk"][min(3, max(0, star - 1))]
        return int(round(champ["atk"] * m))

    def get_skill_pct(self, champ, star):
        pcts = champ.get("skill_pcts")
        if pcts and len(pcts) >= 4:
            return pcts[min(3, max(0, star - 1))]
        return 2.0 + (star - 1) * 0.6

    def start_combat(self):
        if self.phase != "PREP":
            return
        if not self.board_units:
            self.status_msg = "棋盤上至少需要 1 隻我方角色才能開始戰鬥！"
            return
        self.phase = "COMBAT"
        self.selected = None
        self.selected_item_idx = None
        self.selected_consumable = None
        self.dragging = None
        self.combat_units = []
        self.projectiles.clear()
        self.slashes.clear()
        self.rings.clear()
        self.beams.clear()
        self.pillars.clear()
        self.zigzags.clear()
        self.arc_slashes.clear()
        self.particles.clear()

        for u in self.board_units:
            ent = Unit(u.uid, u.champ, u.star, u.row, u.col)
            ent.items = list(u.items)
            ist = self.aggregate_item_stats(u)
            ent.team = "ally"
            ent.ist = ist
            ent.max_hp = self.get_star_hp(u.champ, u.star) + ist.get("hp", 0)
            ent.cur_hp = ent.max_hp + ist.get("shield", 0)
            ent.atk = self.get_star_atk(u.champ, u.star) + ist.get("atk", 0)
            ent.cur_mana = ist.get("mana", 0)
            ent.as_bonus = ist.get("as_pct", 0.0)
            ent.ap_bonus = ist.get("skill_pct", 0.0)
            ent.range += ist.get("range_bonus", 0.0)
            ent.cd = random.uniform(0.3, 0.7)
            self.combat_units.append(ent)

        for u in self.enemy_units:
            ent = Unit(u.uid, u.champ, u.star, u.row, u.col)
            mult = 1.75 ** (u.star - 1)
            ent.team = "enemy"
            ent.max_hp = int(u.champ["hp"] * mult)
            ent.cur_hp = ent.max_hp
            ent.atk = int(u.champ["atk"] * mult)
            ent.cd = random.uniform(0.3, 0.7)
            self.combat_units.append(ent)

        # 開戰怪物召喚與被動（炎魔手臂、皮卡啾石像、守門人魔盾、怨靈發條熊瞬移）
        extra = []
        for u in self.combat_units:
            if not u.champ.get("is_monster"):
                continue
            st = u.champ.get("skill_type")
            p = u.champ.get("params", {})
            if st in ("zakum_boss", "pink_bean_boss") and p.get("summons"):
                for idx, s_name in enumerate(p["summons"]):
                    mc = self.make_monster_champ(s_name)
                    if mc:
                        ent = Unit(9500 + len(self.combat_units) + len(extra), mc, 1, 2, min(6, idx * 2))
                        ent.team = "enemy"
                        ent.summoned_by = u.uid
                        extra.append(ent)
            elif st == "magic_shield":
                u.cur_hp += p.get("shield", 900)
            elif st == "blink_backline":
                u.y = 6.5
        self.combat_units.extend(extra)

        self.status_msg = f"第 {self.round} 回合戰鬥中..."

    def get_champ_theme(self, champ):
        cid = champ.get("id", "")
        if cid in ("fire_poison", "flame_wizard", "red_cellion", "red_wyvern", "firebomb", "cerebes"):
            return "fire"
        if cid in ("ice_lightning", "blue_grupin", "blue_wyvern", "pepe", "lycanthrope", "thunder_breaker"):
            return "ice_lightning"
        if any(k in cid for k in ("night_lord", "night_walker", "shadower", "dual_blade", "khali", "hoyoung", "cadena", "kanna", "malady", "balrog")):
            return "shadow"
        if cid in ("adele", "soul_master", "hero", "hayato", "kaiser", "zero", "ren"):
            return "sword"
        if cid in ("bishop", "paladin", "mihile", "lynn", "lara", "phantom", "angelic_buster", "luster_pixie"):
            return "holy"
        if cid in ("xenon", "kinesis", "pathfinder", "corsair", "cannoneer", "mechanic", "marksman", "bowmaster", "mercedes", "wind_archer", "kain"):
            return "laser"
        return "brawl"

    def spawn_hit_vfx(self, attacker, target, is_skill):
        sp = self.grid_to_screen(attacker.y, attacker.x)
        tp = self.grid_to_screen(target.y, target.x)
        theme = self.get_champ_theme(attacker.champ)
        theme_cols = {
            "fire": (249, 115, 22), "ice_lightning": (56, 189, 248), "shadow": (168, 85, 247),
            "sword": (253, 224, 71), "holy": (74, 222, 128), "laser": (251, 146, 60),
        }
        col = theme_cols.get(theme, FACTION_PALETTES.get(attacker.champ["faction"], FACTION_PALETTES["冒險家"])[0])
        target.hit_flash = 0.16
        dist = max(1.0, math.hypot(tp[0] - sp[0], tp[1] - sp[1]))
        push = 9.0 if is_skill else 4.5
        target.recoil_x = ((tp[0] - sp[0]) / dist) * push
        target.recoil_y = ((tp[1] - sp[1]) / dist) * push
        if is_skill:
            self.shake_timer = 0.18
            self.shake_amp = 9 if (attacker.star == 4 and attacker.champ["cost"] == 5) else 4

        if attacker.range >= 2.2:
            self.projectiles.append([sp[0], sp[1] - 16, tp[0], tp[1] - 16, 0.0, 5.5 if is_skill else 7.5, col, 6 if is_skill else 4])
        else:
            ang = math.atan2(tp[1] - sp[1], tp[0] - sp[0])
            self.arc_slashes.append([sp[0] + math.cos(ang) * 14, sp[1] - 14 + math.sin(ang) * 10, ang, 28 if is_skill else 18, col, 0.20, 0.20])

        if is_skill:
            self.rings.append([sp[0], sp[1] - 4, 10.0, 54.0, col, 0.45, 0.45])
            if theme == "fire":
                self.pillars.append([tp[0], tp[1] - 6, 32, 115, (249, 115, 22), 0.48])
                self.rings.append([tp[0], tp[1] - 6, 10.0, 72.0, (239, 68, 68), 0.50, 0.50])
                cnt, spd = 20, 140
            elif theme == "ice_lightning":
                self.zigzags.append([sp[0], sp[1] - 22, tp[0], tp[1] - 14, (224, 242, 254), 0.30])
                self.zigzags.append([tp[0], tp[1] - 130, tp[0], tp[1] - 10, (56, 189, 248), 0.36])
                self.rings.append([tp[0], tp[1] - 6, 12.0, 68.0, (56, 189, 248), 0.48, 0.48])
                cnt, spd = 18, 120
            elif theme == "shadow":
                for a in (-0.8, 0.0, 0.8):
                    self.slashes.append([tp[0], tp[1] - 14, a, 50, (244, 63, 94) if a == 0 else (168, 85, 247), 0.34, 0.34])
                self.rings.append([tp[0], tp[1] - 10, 8.0, 56.0, (168, 85, 247), 0.40, 0.40])
                cnt, spd = 16, 130
            elif theme == "sword":
                ang = math.atan2(tp[1] - sp[1], tp[0] - sp[0])
                self.arc_slashes.append([tp[0], tp[1] - 14, ang, 40, (253, 224, 71), 0.35, 0.35])
                self.slashes.append([tp[0], tp[1] - 14, ang, 56, (255, 255, 255), 0.30, 0.30])
                cnt, spd = 18, 135
            elif theme == "holy":
                self.pillars.append([tp[0], tp[1] - 6, 30, 120, GOLD_COLOR, 0.50])
                self.pillars.append([sp[0], sp[1] - 6, 26, 100, (74, 222, 128), 0.45])
                self.rings.append([tp[0], tp[1] - 6, 14.0, 70.0, (74, 222, 128), 0.52, 0.52])
                cnt, spd = 18, 110
            elif theme == "laser":
                self.beams.append([sp[0], sp[1] - 16, tp[0], tp[1] - 16, 10, col, 0.34])
                self.rings.append([tp[0], tp[1] - 10, 10.0, 70.0, (251, 146, 60), 0.44, 0.44])
                cnt, spd = 18, 135
            else:
                self.rings.append([tp[0], tp[1] - 8, 10.0, 65.0, (245, 158, 11), 0.45, 0.45])
                cnt, spd = 16, 125
        else:
            cnt, spd = 6, 65

        for _ in range(cnt):
            ang = random.uniform(0, math.tau)
            s = spd * random.uniform(0.4, 1.2)
            self.particles.append([tp[0], tp[1] - 14, math.cos(ang) * s, math.sin(ang) * s - 15, col, random.uniform(2, 4.5), 0.45])

    def update_combat(self, dt):
        allies = [u for u in self.combat_units if u.team == "ally" and u.cur_hp > 0]
        enemies = [u for u in self.combat_units if u.team == "enemy" and u.cur_hp > 0]
        if not allies or not enemies:
            self.finish_combat(len(allies) > 0)
            return

        if self.shake_timer > 0:
            self.shake_timer = max(0.0, self.shake_timer - dt)
        for u in self.combat_units:
            if u.cur_hp <= 0:
                continue
            if u.anim_atk > 0:
                u.anim_atk = max(0.0, u.anim_atk - dt * 3.5)
            if u.hit_flash > 0:
                u.hit_flash = max(0.0, u.hit_flash - dt)
            if u.recoil_x:
                u.recoil_x *= max(0.0, 1.0 - dt * 14.0)
            if u.recoil_y:
                u.recoil_y *= max(0.0, 1.0 - dt * 14.0)
            if u.reflect_timer > 0:
                u.reflect_timer = max(0.0, u.reflect_timer - dt)
            if u.dot_timer > 0:
                u.dot_timer = max(0.0, u.dot_timer - dt)
                u.cur_hp -= u.dot_dps * dt
                if u.cur_hp <= 0:
                    continue
            if u.champ.get("is_monster") and not u.threshold_triggered:
                st = u.champ.get("skill_type")
                p = u.champ.get("params", {})
                if st in ("hp_threshold_summon", "king_slime_combo") and u.cur_hp / max(1, u.max_hp) <= p.get("hp_pct", 0.5):
                    u.threshold_triggered = True
                    for idx, s_name in enumerate(p.get("summons", [])):
                        mc = self.make_monster_champ(s_name)
                        if mc:
                            ent = Unit(9600 + len(self.combat_units), mc, 1, max(0.0, u.y - 0.5), min(6.0, max(0.0, u.x + (idx - 1) * 0.8)))
                            ent.team = u.team
                            self.combat_units.append(ent)
            if u.stun_timer > 0:
                u.stun_timer = max(0.0, u.stun_timer - dt)
                continue

            if u.ist.get("regen", 0) > 0:
                u.sec_timer += dt
                if u.sec_timer >= 1.0:
                    u.sec_timer -= 1.0
                    u.cur_hp = min(u.max_hp, u.cur_hp + u.ist["regen"])

            foes = enemies if u.team == "ally" else allies
            target = min(foes, key=lambda f: math.hypot(f.x - u.x, f.y - u.y))
            dist = math.hypot(target.x - u.x, target.y - u.y)

            if dist > u.range:
                u.x += (target.x - u.x) / dist * dt * 1.45
                u.y += (target.y - u.y) / dist * dt * 1.45
            else:
                u.cd -= dt * (1 + u.as_bonus)
                if u.cd <= 0:
                    u.cd = 0.85
                    u.anim_atk = 1.0
                    u.as_bonus += u.ist.get("rage_as", 0.0)
                    dmg = u.atk
                    if random.random() < u.ist.get("crit_pct", 0.0):
                        dmg = int(dmg * 1.6)
                    is_skill = False
                    is_5g_4star = False
                    if u.champ["mana"] > 0:
                        u.cur_mana += 15 + u.ist.get("onhit_mana", 0)
                        if u.cur_mana >= u.champ["mana"]:
                            u.cur_mana = u.ist.get("refund_mana", 0)
                            base_pct = self.get_skill_pct(u.champ, u.star)
                            dmg = int(u.atk * (base_pct + u.ap_bonus))
                            u.ap_bonus += u.ist.get("cast_ap", 0.0)
                            is_skill = True
                            if u.star == 4 and u.champ["cost"] == 5 and not u.champ.get("is_monster"):
                                is_5g_4star = True
                    if is_5g_4star:
                        cp = self.grid_to_screen(u.y, u.x)
                        self.rings.append([cp[0], cp[1], 20.0, 260.0, (192, 132, 252), 0.7, 0.7])
                        s4name = u.champ.get("skill_4star_name", u.champ["skill"])
                        self.effects.append([cp[0], cp[1] - 42, f"🌟 {s4name}!!", (192, 132, 252), 1.2])
                        for f in foes:
                            f.cur_hp -= dmg
                            f.stun_timer = max(f.stun_timer, 2.5)
                            self.spawn_hit_vfx(u, f, True)
                            fp = self.grid_to_screen(f.y, f.x)
                            self.effects.append([fp[0], fp[1] - 28, f"-{dmg}", (244, 63, 94), 1.0])
                    else:
                        dmg = max(10, int(dmg - target.ist.get("armor", 0) * 0.5) + u.ist.get("spark", 0) + u.ist.get("burn", 0))
                        target.cur_hp -= dmg
                        if u.ist.get("lifesteal", 0) > 0:
                            u.cur_hp = min(u.max_hp, u.cur_hp + int(dmg * u.ist["lifesteal"]))
                        if target.cur_hp <= 0 and target.ist.get("revive", 0) > 0 and not target.revived:
                            target.revived = True
                            target.cur_hp = int(target.max_hp * 0.45)

                        px, py = self.grid_to_screen(target.y, target.x)
                        self.spawn_hit_vfx(u, target, is_skill)
                        txt = f"{u.champ['skill']}! -{dmg}" if is_skill else f"-{dmg}"
                        self.effects.append([px, py - 24, txt, GOLD_COLOR if is_skill else TEXT_COLOR, 0.75])

        for pr in self.projectiles[:]:
            pr[4] += dt * pr[5]
            if pr[4] >= 1.0:
                self.projectiles.remove(pr)
        for sl in self.slashes[:]:
            sl[5] -= dt
            if sl[5] <= 0:
                self.slashes.remove(sl)
        for rg in self.rings[:]:
            rg[5] -= dt
            rg[2] = rg[3] * (1.0 - rg[5] / rg[6])
            if rg[5] <= 0:
                self.rings.remove(rg)
        for bm in self.beams[:]:
            bm[6] -= dt
            if bm[6] <= 0:
                self.beams.remove(bm)
        for pl in self.pillars[:]:
            pl[5] -= dt
            if pl[5] <= 0:
                self.pillars.remove(pl)
        for zz in self.zigzags[:]:
            zz[5] -= dt
            if zz[5] <= 0:
                self.zigzags.remove(zz)
        for arc in self.arc_slashes[:]:
            arc[5] -= dt
            if arc[5] <= 0:
                self.arc_slashes.remove(arc)
        for pt in self.particles[:]:
            pt[0] += pt[2] * dt
            pt[1] += pt[3] * dt
            pt[3] += 120 * dt
            pt[6] -= dt
            if pt[6] <= 0:
                self.particles.remove(pt)
        for ef in self.effects[:]:
            ef[1] -= 28 * dt
            ef[4] -= dt
            if ef[4] <= 0:
                self.effects.remove(ef)

    def finish_combat(self, won):
        self.phase = "PREP"
        self.shake_timer = 0.0
        self.shake_amp = 0
        self.effects.clear()
        self.projectiles.clear()
        self.slashes.clear()
        self.rings.clear()
        self.beams.clear()
        self.pillars.clear()
        self.zigzags.clear()
        self.arc_slashes.clear()
        self.particles.clear()
        interest = min(self.max_interest, self.gold // 10)
        pve_bonus = 2 + self.round
        self.gold += 5 + interest + pve_bonus + (1 if won else 0)

        if not won:
            enemy_left = sum(1 for u in self.combat_units if u.team == "enemy" and u.cur_hp > 0)
            self.hp = max(0, self.hp - (4 + enemy_left * 3))

        # PVE 遞增裝備掉落
        drops = []
        b_id = random.choice(list(BASE_ITEMS.keys()))
        if self.add_item_to_bag(b_id):
            drops.append(get_item_def(b_id)["name"])
        if self.round >= 6 or (self.round >= 3 and random.random() < 0.45):
            c_id = random.choice(list(CRAFTED_ITEMS.keys()))
            if self.add_item_to_bag(c_id):
                drops.append(get_item_def(c_id)["name"])
        if self.reforgers_earned < 5 and (self.round >= 4 or random.random() < 0.6):
            if self.add_item_to_bag("reforger"):
                drops.append("裝備重鑄器")
        if self.round >= 2 and random.random() < 0.5:
            if self.add_item_to_bag("remover"):
                drops.append("裝備消磁器")
        if random.random() < 0.45:
            if self.add_item_to_bag("duplicator_1g"):
                drops.append("1G專用複製器")
        if random.random() < 0.12:
            if self.add_item_to_bag("duplicator_3g"):
                drops.append("3G專用複製器")
        if self.pve_stage_info.get("is_boss") and random.random() < 0.25:
            if self.add_item_to_bag("duplicator_5g"):
                drops.append("5G傳說複製器")

        self.status_msg = f"PVE R{self.round} 結算：+{pve_bonus}G 額外獎金 | 掉落：{', '.join(drops) if drops else '背包已滿'}"

        if self.hp <= 0:
            self.hp = 100
            self.round = 1
            self.gold = 10
            self.level = 3
            self.xp = 0
            self.board_units.clear()
            self.bench = [None] * 8
            self.status_msg = "生命歸零，已重新開始！"
        else:
            self.round += 1
            self.gain_xp(2)

        self.generate_enemies()
        self.refresh_shop(free=True)
        if self.round in (1, 11, 21):
            self.trigger_augment_choice()
        self.trigger_augment_choice()

    # ==========================================
    # 滑鼠與拖曳
    # ==========================================
    def move_to_bench(self, drag_u, src_type, src_key, target_idx):
        occupant = self.bench[target_idx]
        if src_type == "bench":
            self.bench[src_key], self.bench[target_idx] = occupant, drag_u
        else:
            if occupant:
                occupant.row, occupant.col = drag_u.row, drag_u.col
                self.board_units.append(occupant)
            if drag_u in self.board_units:
                self.board_units.remove(drag_u)
            self.bench[target_idx] = drag_u

    def handle_mouse_down(self, pos, button):
        if button != 1:
            return
        if self.augment_modal:
            m = self.augment_modal
            for i, rr in enumerate(m["reroll_rects"]):
                if rr.collidepoint(pos):
                    if m["rerolls_left"] > 0:
                        cands = [a for a in AUGMENTS[m["tier"]] if a["id"] not in m["used_ids"]]
                        if cands:
                            nxt = random.choice(cands)
                            m["used_ids"].add(nxt["id"])
                            m["choices"][i] = nxt
                            m["rerolls_left"] -= 1
                    return
            for i, cr in enumerate(m["card_rects"]):
                if cr.collidepoint(pos):
                    self.apply_augment(m["choices"][i], m["tier"])
                    self.augment_modal = None
                    return
            return
        if self.btn_recipe_rect.collidepoint(pos):
            self.show_recipe_modal = not self.show_recipe_modal
            return
        if self.show_recipe_modal:
            self.show_recipe_modal = False
            return
        if self.btn_fight_rect.collidepoint(pos) and self.phase == "PREP":
            self.start_combat()
            return
        if self.phase != "PREP":
            return

        if self.btn_xp_rect.collidepoint(pos):
            self.buy_xp()
            return
        if self.btn_roll_rect.collidepoint(pos):
            self.refresh_shop(free=False)
            return

        # 點擊疊加消耗品（重鑄器／消磁器）
        for cid, cr in self.cons_rects.items():
            if cr.collidepoint(pos):
                if self.consumables.get(cid, 0) > 0:
                    self.selected_item_idx = None
                    self.selected_consumable = None if self.selected_consumable == cid else cid
                return

        # 點擊右側裝備欄位（選取或與另一件散件合成）
        for i, r in enumerate(self.item_rects):
            if r.collidepoint(pos):
                iid = self.item_bag[i]
                if not iid:
                    self.selected_item_idx = None
                    return
                if self.selected_item_idx == i:
                    self.selected_item_idx = None
                elif self.selected_item_idx is not None:
                    prev_id = self.item_bag[self.selected_item_idx]
                    crafted = craft_pair(prev_id, iid)
                    if crafted:
                        self.item_bag[self.selected_item_idx] = None
                        self.item_bag[i] = crafted
                        self.selected_item_idx = None
                        self.status_msg = f"⚒️ 背包合成成功：【{get_item_def(crafted)['name']}】！"
                        return
                    self.selected_consumable = None
                    self.selected_item_idx = i
                else:
                    self.selected_consumable = None
                    self.selected_item_idx = i
                return

        for i, r in enumerate(self.shop_rects):
            if r.collidepoint(pos):
                self.buy_shop_slot(i)
                return

        for i, r in enumerate(self.bench_rects):
            if r.collidepoint(pos):
                u = self.bench[i]
                if u and self.selected_consumable:
                    self.apply_consumable_to_unit(self.selected_consumable, u)
                    return
                if u and self.selected_item_idx is not None:
                    self.equip_item_on_unit(self.selected_item_idx, u)
                    return
                if u:
                    if self.selected and self.selected[0] == "board":
                        b_unit = next((x for x in self.board_units if x.uid == self.selected[1]), None)
                        if b_unit:
                            self.move_to_bench(b_unit, "board", b_unit.uid, i)
                            self.selected = None
                            return
                    self.selected = ("bench", i)
                    self.dragging = {"unit": u, "from": ("bench", i), "start_pos": pos, "pos": pos, "moved": False}
                elif self.selected:
                    if self.selected[0] == "board":
                        b_unit = next((x for x in self.board_units if x.uid == self.selected[1]), None)
                        if b_unit:
                            self.move_to_bench(b_unit, "board", b_unit.uid, i)
                    elif self.selected[0] == "bench":
                        b_unit = self.bench[self.selected[1]]
                        if b_unit:
                            self.move_to_bench(b_unit, "bench", self.selected[1], i)
                    self.selected = None
                return

        cell = self.screen_to_grid(*pos)
        if cell:
            row, col = cell
            u = next((x for x in self.board_units if x.row == row and x.col == col), None)
            if u and self.selected_consumable:
                self.apply_consumable_to_unit(self.selected_consumable, u)
                return
            if u and self.selected_item_idx is not None:
                self.equip_item_on_unit(self.selected_item_idx, u)
                return
            if u:
                self.selected = ("board", u.uid)
                self.dragging = {"unit": u, "from": ("board", u.uid), "start_pos": pos, "pos": pos, "moved": False}
            elif self.selected and row >= 4:
                self.place_selected_to_board(row, col)

    def handle_mouse_up(self, pos):
        if not self.dragging or self.phase != "PREP":
            self.dragging = None
            return
        drag_u = self.dragging["unit"]
        src_type, src_key = self.dragging["from"]
        moved = self.dragging["moved"]
        self.dragging = None
        if not moved:
            return

        for i, r in enumerate(self.bench_rects):
            if r.collidepoint(pos):
                self.move_to_bench(drag_u, src_type, src_key, i)
                self.selected = None
                return

        cell = self.screen_to_grid(*pos)
        if cell and cell[0] >= 4:
            row, col = cell
            occupant = next((x for x in self.board_units if x.row == row and x.col == col), None)
            if src_type == "bench":
                if not occupant and len(self.board_units) >= self.level:
                    self.status_msg = f"已達上場上限 ({self.level})！"
                    return
                self.bench[src_key] = occupant
                if occupant:
                    self.board_units.remove(occupant)
                drag_u.row, drag_u.col = row, col
                self.board_units.append(drag_u)
            else:
                if occupant and occupant.uid != drag_u.uid:
                    occupant.row, occupant.col = drag_u.row, drag_u.col
                drag_u.row, drag_u.col = row, col
            self.selected = None

    def place_selected_to_board(self, row, col):
        occupant = next((x for x in self.board_units if x.row == row and x.col == col), None)
        if self.selected[0] == "bench":
            idx = self.selected[1]
            u = self.bench[idx]
            if not u:
                return
            if not occupant and len(self.board_units) >= self.level:
                self.status_msg = f"已達上場上限 ({self.level})！"
                return
            self.bench[idx] = occupant
            if occupant:
                self.board_units.remove(occupant)
            u.row, u.col = row, col
            self.board_units.append(u)
        else:
            u = next((x for x in self.board_units if x.uid == self.selected[1]), None)
            if u:
                if occupant:
                    occupant.row, occupant.col = u.row, u.col
                u.row, u.col = row, col
        self.selected = None

    # ==========================================
    # 繪製
    # ==========================================
    def draw_iso_tile(self, sx, sy, fill, border):
        hw = self.tile_w * 0.52
        hh = self.tile_h * 0.52
        pts = [(sx, sy - hh), (sx + hw, sy), (sx, sy + hh), (sx - hw, sy)]
        pygame.draw.polygon(self.screen, fill, pts)
        pygame.draw.polygon(self.screen, border, pts, 1)

    def draw_unit(self, u, px, py, is_enemy=False):
        col = (239, 68, 68) if is_enemy else COST_COLORS.get(u.champ["cost"], (96, 165, 250))
        size = int(34 + (u.star - 1) * 4.5)
        bob = math.sin(self.elapsed * 5.0 + u.uid) * 2.2
        lunge_x = u.recoil_x + (math.sin(u.anim_atk * math.pi) * (-6 if is_enemy else 6) if u.anim_atk > 0 else 0)
        lunge_y = u.recoil_y + (math.sin(u.anim_atk * math.pi) * (6 if is_enemy else -6) if u.anim_atk > 0 else 0)

        is_sel = self.selected == ("board", u.uid)
        if u.star >= 4:
            pygame.draw.ellipse(self.screen, (192, 132, 252), (px - 24, py - 6, 48, 22), 2)
        elif not is_enemy and self.phase == "PREP":
            shop_up = self.get_shop_upgradeable_map()
            if shop_up.get(u.champ["id"], 0) > 0:
                pygame.draw.ellipse(self.screen, GOLD_COLOR, (px - 23, py - 5, 46, 20), 2)
                self.screen.blit(self.font_xs.render(f"▲可升{shop_up[u.champ['id']]}★", True, GOLD_COLOR), (px - 22, py - 48))
        pygame.draw.ellipse(self.screen, (8, 12, 22), (px - 18, py - 2, 36, 14))
        pygame.draw.ellipse(self.screen, GOLD_COLOR if is_sel else col, (px - 18, py - 2, 36, 14), 2)

        sprite = self.get_16bit_sprite(u.champ, size=size, flip_x=is_enemy)
        self.screen.blit(sprite, (int(px - size // 2 + lunge_x), int(py - size - 2 + bob + lunge_y)))
        if u.hit_flash > 0:
            pygame.draw.circle(self.screen, (255, 255, 255), (int(px), int(py - size * 0.55)), int(size * 0.42), 2)

        top_y = py - size - 6 + bob
        star_surf = self.font_xs.render("★" * u.star, True, GOLD_COLOR)
        self.screen.blit(star_surf, star_surf.get_rect(center=(px, top_y - 6)))

        name_surf = self.font_xs.render(u.champ["name"], True, TEXT_COLOR)
        self.screen.blit(name_surf, name_surf.get_rect(center=(px, py + 17)))

        if u.items:
            start_x = px - ((len(u.items) - 1) * 10) / 2
            for idx, iid in enumerate(u.items):
                d = get_item_def(iid)
                c = GOLD_COLOR if iid in CRAFTED_ITEMS else hex_to_rgb(d["color"])
                ix = int(start_x + idx * 10)
                iy = int(py + 24)
                pygame.draw.rect(self.screen, c, (ix - 4, iy - 4, 8, 8))
                pygame.draw.rect(self.screen, (255, 255, 255), (ix - 4, iy - 4, 8, 8), 1)

        if self.phase == "COMBAT" and u.max_hp > 0:
            bw = 38
            hp_ratio = max(0.0, u.cur_hp / u.max_hp)
            pygame.draw.rect(self.screen, (20, 20, 30), (px - bw // 2, top_y, bw, 5))
            pygame.draw.rect(self.screen, (239, 68, 68) if is_enemy else (34, 197, 94), (px - bw // 2, top_y, int(bw * hp_ratio), 5))

    def draw_item_tooltip(self, mouse_pos, item_id):
        d = get_item_def(item_id)
        if not d:
            return
        lines = wrap_text(self.font_xs, d["desc"], 240)
        recipe_txt = ""
        if item_id in CRAFTED_ITEMS:
            recipe_txt = "合成路線：" + " + ".join(get_item_def(r)["name"] for r in d["recipe"])
        elif item_id == "reforger":
            recipe_txt = "使用方式：點選後再點已有裝備的角色"
        else:
            recipe_txt = "初始散件：兩件可合成強大成裝（按 [I] 看合成表）"

        box_w = 265
        box_h = 66 + len(lines) * 16
        tx = min(WIDTH - box_w - 10, mouse_pos[0] + 16)
        ty = max(10, min(HEIGHT - box_h - 10, mouse_pos[1] - 20))
        pygame.draw.rect(self.screen, (12, 18, 34), (tx, ty, box_w, box_h), border_radius=8)
        pygame.draw.rect(self.screen, GOLD_COLOR, (tx, ty, box_w, box_h), 1, border_radius=8)
        self.screen.blit(self.font_md.render(d["name"], True, GOLD_COLOR), (tx + 10, ty + 8))
        for idx, line in enumerate(lines):
            self.screen.blit(self.font_xs.render(line, True, TEXT_COLOR), (tx + 10, ty + 32 + idx * 16))
        self.screen.blit(self.font_xs.render(recipe_txt, True, (147, 197, 253)), (tx + 10, ty + 36 + len(lines) * 16))

    def draw_unit_tooltip(self, mouse_pos, unit_or_champ, star, items=None):
        champ = unit_or_champ.champ if isinstance(unit_or_champ, Unit) else unit_or_champ
        items = unit_or_champ.items if isinstance(unit_or_champ, Unit) else (items or [])
        hp = champ["hp"] if champ.get("is_monster") else self.get_star_hp(champ, star)
        atk = champ["atk"] if champ.get("is_monster") else self.get_star_atk(champ, star)
        pct = int(round(self.get_skill_pct(champ, star) * 100))
        is_5g4 = star == 4 and champ["cost"] == 5 and "skill_4star_name" in champ
        sname = champ["skill_4star_name"] if is_5g4 else champ["skill"]
        sdesc = champ["skill_4star_desc"] if is_5g4 else champ.get("skill_desc", "")
        skill_lines = wrap_text(self.font_xs, sdesc, 235)
        box_w = 265
        box_h = 94 + len(skill_lines) * 16 + (18 + len(items) * 16 if items else 0)
        tx = min(WIDTH - box_w - 10, mouse_pos[0] + 16)
        ty = max(10, min(HEIGHT - box_h - 10, mouse_pos[1] - 20))

        pygame.draw.rect(self.screen, (12, 18, 34), (tx, ty, box_w, box_h), border_radius=8)
        pygame.draw.rect(self.screen, GOLD_COLOR, (tx, ty, box_w, box_h), 1, border_radius=8)
        self.screen.blit(self.font_md.render(f"{champ['name']} {'★' * star} ({champ['cost']}G)", True, COST_COLORS.get(champ["cost"], TEXT_COLOR)), (tx + 10, ty + 8))
        self.screen.blit(self.font_xs.render(f"{champ['faction']} ・ {'/'.join(champ['classes'])}", True, (147, 197, 253)), (tx + 10, ty + 30))
        self.screen.blit(self.font_xs.render(f"生命 {hp} | 攻擊 {atk} | 魔力 {champ['mana'] if champ['mana'] > 0 else '精氣'}", True, TEXT_COLOR), (tx + 10, ty + 48))
        self.screen.blit(self.font_xs.render(f"技能：{sname}（{pct}%）", True, GOLD_COLOR), (tx + 10, ty + 68))
        for idx, line in enumerate(skill_lines):
            self.screen.blit(self.font_xs.render(line, True, (226, 232, 240)), (tx + 10, ty + 86 + idx * 16))
        if items:
            iy = ty + 90 + len(skill_lines) * 16
            self.screen.blit(self.font_xs.render(f"裝備 ({len(items)}/3)：", True, GOLD_COLOR), (tx + 10, iy))
            for idx, iid in enumerate(items):
                d = get_item_def(iid)
                self.screen.blit(self.font_xs.render(f"• {d['name']}", True, (253, 224, 71)), (tx + 14, iy + 16 + idx * 16))

    def draw_recipe_overlay(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((5, 8, 18, 220))
        self.screen.blit(overlay, (0, 0))
        box = pygame.Rect(140, 80, 1000, 560)
        pygame.draw.rect(self.screen, PANEL_COLOR, box, border_radius=12)
        pygame.draw.rect(self.screen, GOLD_COLOR, box, 2, border_radius=12)
        self.screen.blit(self.font_lg.render("📖 6 × 6 閉環裝備合成表（點擊任意處關閉）", True, GOLD_COLOR), (box.x + 24, box.y + 18))

        base_keys = list(BASE_ITEMS.keys())
        cw, ch = 136, 66
        sx, sy = box.x + 24, box.y + 66
        for c_idx, bk in enumerate(base_keys):
            b = BASE_ITEMS[bk]
            self.screen.blit(self.font_sm.render(b["name"], True, hex_to_rgb(b["color"])), (sx + 130 + c_idx * cw + 20, sy + 10))
        for r_idx, rk in enumerate(base_keys):
            rb = BASE_ITEMS[rk]
            ry = sy + 42 + r_idx * ch
            self.screen.blit(self.font_sm.render(rb["name"], True, hex_to_rgb(rb["color"])), (sx + 10, ry + 20))
            for c_idx, ck in enumerate(base_keys):
                rx = sx + 130 + c_idx * cw
                cid = craft_pair(rk, ck)
                cdef = get_item_def(cid)
                pygame.draw.rect(self.screen, (30, 41, 59), (rx + 2, ry + 2, cw - 6, ch - 6), border_radius=6)
                pygame.draw.rect(self.screen, BORDER_COLOR, (rx + 2, ry + 2, cw - 6, ch - 6), 1, border_radius=6)
                self.screen.blit(self.font_xs.render(cdef["name"], True, GOLD_COLOR), (rx + 10, ry + 12))
                self.screen.blit(self.font_xs.render(cdef["role"], True, (147, 197, 253)), (rx + 10, ry + 32))

    def draw(self):
        self.screen.fill(BG_COLOR)
        pygame.draw.rect(self.screen, PANEL_COLOR, (0, 0, WIDTH, 46))
        pygame.draw.line(self.screen, BORDER_COLOR, (0, 46), (WIDTH, 46))
        boss_tag = " 【BOSS】" if self.pve_stage_info.get("is_boss") else ""
        top_text = f"🍁 新楓之谷 2.5D 自走棋 (PVE {self.pve_stage_info['region']}{boss_tag}) | 第 {self.round} 關 ({'備戰' if self.phase == 'PREP' else '戰鬥'}) | [D]刷新 [I]合成表"
        self.screen.blit(self.font_md.render(top_text, True, TEXT_COLOR), (16, 12))

        # 左側羈絆面板
        pygame.draw.rect(self.screen, PANEL_COLOR, (0, 46, 275, HEIGHT - 46))
        pygame.draw.line(self.screen, BORDER_COLOR, (275, 46), (275, HEIGHT))
        self.screen.blit(self.font_md.render("⚡ 場上羈絆與能力詳情", True, GOLD_COLOR), (14, 58))
        syn = calculate_synergies([u.champ["name"] for u in self.board_units])
        synergy_rows = []
        for f, info in syn["factions"].items():
            synergy_rows.append((f, "勢力", info["count"], info["active_tier"], info["breakpoints"], FACTIONS[f]))
        for c, info in syn["classes"].items():
            synergy_rows.append((c, "職業", info["count"], info["active_tier"], info["breakpoints"], CLASSES[c]))
        synergy_rows.sort(key=lambda x: (x[3] > 0, x[2]), reverse=True)

        y_off = 90
        for name, kind, cnt, tier, bps, raw_info in synergy_rows:
            if y_off > HEIGHT - 80:
                break
            effect_text = raw_info.get("tier_effects", {}).get(tier) if tier > 0 else raw_info["desc"]
            lines = wrap_text(self.font_xs, effect_text or raw_info["desc"], 236)[:2]
            box_h = 34 + len(lines) * 15
            pygame.draw.rect(self.screen, (55, 48, 28) if tier > 0 else (30, 38, 62), (10, y_off, 255, box_h), border_radius=6)
            pygame.draw.rect(self.screen, GOLD_COLOR if tier > 0 else BORDER_COLOR, (10, y_off, 255, box_h), 1, border_radius=6)
            lbl = f"[{kind}] {name}  {cnt}  ({'/'.join(str(b) for b in bps)})"
            self.screen.blit(self.font_sm.render(lbl, True, GOLD_COLOR if tier > 0 else TEXT_COLOR), (18, y_off + 6))
            for li, line in enumerate(lines):
                self.screen.blit(self.font_xs.render(line, True, (253, 224, 71) if tier > 0 else MUTED_COLOR), (18, y_off + 26 + li * 15))
            y_off += box_h + 6

        # 右側裝備面板
        pygame.draw.rect(self.screen, PANEL_COLOR, (1026, 46, 254, 480))
        pygame.draw.line(self.screen, BORDER_COLOR, (1026, 46), (1026, 526))
        self.screen.blit(self.font_md.render("🎒 裝備欄位", True, GOLD_COLOR), (1038, 56))
        pygame.draw.rect(self.screen, (65, 52, 24), self.btn_recipe_rect, border_radius=6)
        pygame.draw.rect(self.screen, GOLD_COLOR, self.btn_recipe_rect, 1, border_radius=6)
        self.screen.blit(self.font_xs.render("📖 合成表 [I]", True, GOLD_COLOR), (self.btn_recipe_rect.x + 12, self.btn_recipe_rect.y + 6))

        # 疊加消耗品列
        for cid, cr in self.cons_rects.items():
            cnt = self.consumables.get(cid, 0)
            is_sel = self.selected_consumable == cid
            d = CONSUMABLES[cid]
            pygame.draw.rect(self.screen, (30, 41, 59) if cnt > 0 else (20, 26, 42), cr, border_radius=6)
            pygame.draw.rect(self.screen, GOLD_COLOR if is_sel else BORDER_COLOR, cr, 2 if is_sel else 1, border_radius=6)
            short_lbl = d["short"]
            lbl = f"{short_lbl}x{cnt}"
            self.screen.blit(self.font_xs.render(lbl, True, hex_to_rgb(d["color"]) if cnt > 0 else MUTED_COLOR), (cr.x + 5, cr.y + 8))

        for i, r in enumerate(self.item_rects):
            iid = self.item_bag[i]
            is_sel = self.selected_item_idx == i
            pygame.draw.rect(self.screen, (30, 41, 59) if iid else (20, 26, 42), r, border_radius=6)
            pygame.draw.rect(self.screen, GOLD_COLOR if is_sel else BORDER_COLOR, r, 2 if is_sel else 1, border_radius=6)
            if iid:
                d = get_item_def(iid)
                col = GOLD_COLOR if iid in CRAFTED_ITEMS else hex_to_rgb(d["color"])
                pygame.draw.rect(self.screen, col, (r.x + 16, r.y + 6, 20, 18), border_radius=4)
                self.screen.blit(self.font_xs.render(d["short"], True, (255, 255, 255)), (r.x + 20, r.y + 8))
                self.screen.blit(self.font_xs.render(d["name"][:4], True, TEXT_COLOR), (r.x + 4, r.y + 28))

        # 棋盤
        mouse_pos = pygame.mouse.get_pos()
        hover_cell = self.screen_to_grid(*mouse_pos)
        for r in range(ROWS):
            for c in range(COLS):
                px, py = self.grid_to_screen(r, c)
                fill, bdr = ((48, 26, 36), (130, 56, 68)) if r < 4 else ((26, 44, 78), (74, 118, 190))
                if hover_cell == (r, c) and r >= 4 and self.phase == "PREP":
                    fill, bdr = (78, 72, 34), GOLD_COLOR
                self.draw_iso_tile(px, py, fill, bdr)

        if self.phase == "COMBAT":
            for u in sorted([x for x in self.combat_units if x.cur_hp > 0], key=lambda k: k.y):
                self.draw_unit(u, *self.grid_to_screen(u.y, u.x), is_enemy=(u.team == "enemy"))
        else:
            for u in self.enemy_units:
                self.draw_unit(u, *self.grid_to_screen(u.row, u.col), is_enemy=True)
            for u in sorted(self.board_units, key=lambda k: k.row):
                if self.dragging and self.dragging["moved"] and self.dragging["unit"].uid == u.uid:
                    continue
                self.draw_unit(u, *self.grid_to_screen(u.row, u.col), is_enemy=False)

        # 技能元素光柱、貫穿雷射光束、光環、斬擊線、飛行彈道與打擊火花粒子
        for pl in self.pillars:
            pygame.draw.rect(self.screen, pl[4], (int(pl[0] - pl[2] // 2), int(pl[1] - pl[3]), pl[2], pl[3]))
        for bm in self.beams:
            pygame.draw.line(self.screen, bm[5], (bm[0], bm[1]), (bm[2], bm[3]), bm[4])
            pygame.draw.line(self.screen, (255, 255, 255), (bm[0], bm[1]), (bm[2], bm[3]), max(2, bm[4] // 3))
        for rg in self.rings:
            r_int = max(2, int(rg[2]))
            pygame.draw.ellipse(self.screen, rg[4], (int(rg[0] - r_int), int(rg[1] - r_int * 0.55), r_int * 2, int(r_int * 1.1)), 2)
        for sl in self.slashes:
            half = sl[3] / 2.0
            dx, dy = math.cos(sl[2]) * half, math.sin(sl[2]) * half
            pygame.draw.line(self.screen, sl[4], (sl[0] - dx, sl[1] - dy), (sl[0] + dx, sl[1] + dy), 3)
        for zz in self.zigzags:
            pts = [(zz[0], zz[1])]
            for s in range(1, 5):
                t = s / 5.0
                pts.append((zz[0] + (zz[2] - zz[0]) * t + random.randint(-9, 9), zz[1] + (zz[3] - zz[1]) * t + random.randint(-6, 6)))
            pts.append((zz[2], zz[3]))
            pygame.draw.lines(self.screen, zz[4], False, pts, 3)
        for arc in self.arc_slashes:
            rect = pygame.Rect(int(arc[0] - arc[3]), int(arc[1] - arc[3]), int(arc[3] * 2), int(arc[3] * 2))
            pygame.draw.arc(self.screen, arc[4], rect, -arc[2] - 0.85, -arc[2] + 0.85, 4)
        for pr in self.projectiles:
            px = pr[0] + (pr[2] - pr[0]) * pr[4]
            py = pr[1] + (pr[3] - pr[1]) * pr[4]
            pygame.draw.circle(self.screen, pr[6], (int(px), int(py)), pr[7])
            pygame.draw.circle(self.screen, (255, 255, 255), (int(px), int(py)), pr[7], 1)
        for pt in self.particles:
            pygame.draw.rect(self.screen, pt[4], (int(pt[0]), int(pt[1]), int(pt[5]), int(pt[5])))

        for ef in self.effects:
            surf = self.font_sm.render(ef[2], True, ef[3])
            self.screen.blit(surf, surf.get_rect(center=(ef[0], ef[1])))

        self.screen.blit(self.font_sm.render(self.status_msg, True, GOLD_COLOR), (286, 504))

        # 底部備戰席、商店與右下角 HUD
        pygame.draw.rect(self.screen, PANEL_COLOR, (276, 526, WIDTH - 276, HEIGHT - 526))
        pygame.draw.line(self.screen, BORDER_COLOR, (276, 526), (WIDTH, 526))

        shop_up = self.get_shop_upgradeable_map() if self.phase == "PREP" else {}
        for i, r in enumerate(self.bench_rects):
            u = self.bench[i]
            is_sel = self.selected == ("bench", i)
            is_up = u is not None and u.star < 4 and shop_up.get(u.champ["id"], 0) > 0
            pygame.draw.rect(self.screen, (32, 42, 68) if u else (22, 28, 46), r, border_radius=6)
            pygame.draw.rect(self.screen, GOLD_COLOR if (is_sel or is_up) else BORDER_COLOR, r, 2 if (is_sel or is_up) else 1, border_radius=6)
            if u:
                self.screen.blit(self.get_16bit_sprite(u.champ, size=24), (r.x + 4, r.y + 14))
                self.screen.blit(self.font_xs.render("★" * u.star, True, GOLD_COLOR), (r.x + 30, r.y + 6))
                self.screen.blit(self.font_xs.render(u.champ["name"], True, COST_COLORS[u.champ["cost"]]), (r.x + 30, r.y + 24))
            else:
                self.screen.blit(self.font_xs.render(f"空位 {i+1}", True, MUTED_COLOR), (r.x + 24, r.y + 19))

        pygame.draw.rect(self.screen, (37, 99, 235), self.btn_xp_rect, border_radius=8)
        self.screen.blit(self.font_sm.render("購買經驗 (4G)", True, TEXT_COLOR), (self.btn_xp_rect.x + 16, self.btn_xp_rect.y + 10))
        pygame.draw.rect(self.screen, (217, 119, 6), self.btn_roll_rect, border_radius=8)
        self.screen.blit(self.font_sm.render("刷新 (2G) [D]", True, TEXT_COLOR), (self.btn_roll_rect.x + 18, self.btn_roll_rect.y + 10))

        for i, r in enumerate(self.shop_rects):
            c = self.shop[i]
            if c:
                up_star = self.will_shop_card_upgrade(c)
                pygame.draw.rect(self.screen, (30, 41, 59), r, border_radius=8)
                pygame.draw.rect(self.screen, GOLD_COLOR if up_star else COST_COLORS.get(c["cost"], BORDER_COLOR), r, 3 if up_star else 2, border_radius=8)
                if up_star:
                    self.screen.blit(self.font_xs.render(f"✨可升{up_star}★", True, GOLD_COLOR), (r.x + 52, r.y + 6))
                self.screen.blit(self.get_16bit_sprite(c, size=26), (r.x + 6, r.y + 28))
                self.screen.blit(self.font_sm.render(c["name"], True, TEXT_COLOR), (r.x + 6, r.y + 6))
                self.screen.blit(self.font_xs.render(f"{c['cost']}G", True, GOLD_COLOR), (r.right - 24, r.y + 8))
                self.screen.blit(self.font_xs.render(c["faction"], True, MUTED_COLOR), (r.x + 36, r.y + 30))
                self.screen.blit(self.font_xs.render("/".join(c["classes"]), True, (190, 210, 255)), (r.x + 36, r.y + 48))

        interest = min(self.max_interest, self.gold // 10)
        pygame.draw.rect(self.screen, (15, 23, 42), self.hud_rect, border_radius=8)
        pygame.draw.rect(self.screen, BORDER_COLOR, self.hud_rect, 1, border_radius=8)
        self.screen.blit(self.font_sm.render(f"❤️ 生命: {self.hp}    🪙 金幣: {self.gold}G (+{interest})", True, GOLD_COLOR), (self.hud_rect.x + 10, self.hud_rect.y + 9))
        self.screen.blit(self.font_sm.render(f"⭐ Lv.{self.level} ({self.xp}/{LEVEL_XP[self.level]})   上場: {len(self.board_units)}/{self.level}", True, (147, 197, 253)), (self.hud_rect.x + 10, self.hud_rect.y + 33))

        pygame.draw.rect(self.screen, (22, 163, 74) if self.phase == "PREP" else (71, 85, 105), self.btn_fight_rect, border_radius=10)
        self.screen.blit(self.font_lg.render("開始戰鬥", True, TEXT_COLOR), (self.btn_fight_rect.x + 76, self.btn_fight_rect.y + 28))

        if self.dragging and self.dragging["moved"]:
            self.draw_unit(self.dragging["unit"], *self.dragging["pos"], is_enemy=False)

        if self.show_recipe_modal:
            self.draw_recipe_overlay()
        elif self.augment_modal:
            self.draw_augment_overlay()
        else:
            # 懸浮 Tooltip（裝備優先，其次角色）
            shown = False
            for cid, cr in self.cons_rects.items():
                if cr.collidepoint(mouse_pos):
                    self.draw_item_tooltip(mouse_pos, cid)
                    shown = True
                    break
            if not shown:
                for i, r in enumerate(self.item_rects):
                    if r.collidepoint(mouse_pos) and self.item_bag[i]:
                        self.draw_item_tooltip(mouse_pos, self.item_bag[i])
                        shown = True
                        break
            if not shown:
                for i, r in enumerate(self.shop_rects):
                    if r.collidepoint(mouse_pos) and self.shop[i]:
                        self.draw_unit_tooltip(mouse_pos, self.shop[i], 1)
                        shown = True
                        break
            if not shown:
                for i, r in enumerate(self.bench_rects):
                    if r.collidepoint(mouse_pos) and self.bench[i]:
                        self.draw_unit_tooltip(mouse_pos, self.bench[i], self.bench[i].star)
                        shown = True
                        break
            if not shown and hover_cell:
                pool = self.combat_units if self.phase == "COMBAT" else (self.board_units + self.enemy_units)
                for u in pool:
                    ur = int(round(u.y)) if self.phase == "COMBAT" else u.row
                    uc = int(round(u.x)) if self.phase == "COMBAT" else u.col
                    if (ur, uc) == hover_cell and u.cur_hp > 0:
                        self.draw_unit_tooltip(mouse_pos, u, u.star)
                        break

        pygame.display.flip()

    def run(self):
        running = True
        while running:
            dt = self.clock.tick(FPS) / 1000.0
            self.elapsed += dt
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_d and self.phase == "PREP":
                        self.refresh_shop(free=False)
                    elif event.key == pygame.K_e and self.phase == "PREP":
                        self.sell_hovered_or_selected(pygame.mouse.get_pos())
                    elif event.key == pygame.K_i:
                        self.show_recipe_modal = not self.show_recipe_modal
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    self.handle_mouse_down(event.pos, event.button)
                elif event.type == pygame.MOUSEMOTION:
                    if self.dragging:
                        self.dragging["pos"] = event.pos
                        if math.hypot(event.pos[0] - self.dragging["start_pos"][0], event.pos[1] - self.dragging["start_pos"][1]) > 6:
                            self.dragging["moved"] = True
                elif event.type == pygame.MOUSEBUTTONUP:
                    if event.button == 1:
                        self.handle_mouse_up(event.pos)

            if self.phase == "COMBAT":
                self.update_combat(dt)
            self.draw()

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    app = MapleAutochessApp()
    app.run()
