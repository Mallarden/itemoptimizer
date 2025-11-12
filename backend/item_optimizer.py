import json
import os

class ItemOptimizer:
    def __init__(self, riot_api):
        self.riot_api = riot_api
        self.items = riot_api.items
        self.champions = riot_api.champions
        self.mythic_items = self._categorize_items()
    
    def _categorize_items(self):
        """Categorize items by type for recommendations"""
        return {
            'armor_pen': [3036, 3033, 3142, 6676],  # LDR, Mortal Reminder, Youmuu's, etc
            'magic_pen': [3135, 3165, 6653],  # Void Staff, Morello, Liandry's
            'armor': [3742, 3068, 6333],  # Dead Man's, Sunfire, etc
            'mr': [3065, 3194, 3156],  # Spirit Visage, Adaptive Helm, Maw
            'grievous': [3033, 3123, 3165],  # Mortal Reminder, Executioner's, Morello
        }
    
    def load_game_data_legacy(self):
        """Legacy simplified data (backup)"""
        legacy_items = {
            3031: {"name": "Infinity Edge", "stats": {"ad": 70, "crit": 20}},
            3153: {"name": "Blade of the Ruined King", "stats": {"ad": 40, "as": 25}},
            6632: {"name": "Divine Sunderer", "stats": {"ad": 40, "hp": 400}},
            3074: {"name": "Ravenous Hydra", "stats": {"ad": 70, "ah": 20}},
            3142: {"name": "Youmuu's Ghostblade", "stats": {"ad": 55, "lethality": 18}},
            3036: {"name": "Lord Dominik's Regards", "stats": {"ad": 35, "crit": 20, "pen": 30}},
            3033: {"name": "Mortal Reminder", "stats": {"ad": 35, "crit": 20, "gw": 40}},
            3094: {"name": "Rapid Firecannon", "stats": {"ad": 45, "as": 20, "crit": 20}},
            3085: {"name": "Runaan's Hurricane", "stats": {"ad": 45, "as": 40, "crit": 20}},
            6671: {"name": "Galeforce", "stats": {"ad": 55, "as": 20, "crit": 20}},
            6672: {"name": "Kraken Slayer", "stats": {"ad": 45, "as": 25, "crit": 20}},
            # AP Items
            3089: {"name": "Rabadon's Deathcap", "stats": {"ap": 120}},
            3157: {"name": "Zhonya's Hourglass", "stats": {"ap": 80, "armor": 45}},
            3165: {"name": "Morellonomicon", "stats": {"ap": 90, "hp": 250}},
            4633: {"name": "Riftmaker", "stats": {"ap": 80, "hp": 350}},
            6653: {"name": "Liandry's Anguish", "stats": {"ap": 80, "hp": 300}},
            3135: {"name": "Void Staff", "stats": {"ap": 85, "pen": 40}},
            # Tank Items
            3068: {"name": "Sunfire Aegis", "stats": {"hp": 450, "armor": 50}},
            6630: {"name": "Goredrinker", "stats": {"ad": 55, "hp": 400}},
            3742: {"name": "Dead Man's Plate", "stats": {"hp": 300, "armor": 45}},
            3065: {"name": "Spirit Visage", "stats": {"hp": 400, "mr": 55}},
            3194: {"name": "Adaptive Helm", "stats": {"hp": 350, "mr": 55}},
        }
        return legacy_items
    
    def get_champion_name_legacy(self, champion_id):
        """Convert champion ID to name (legacy fallback)"""
        champion_map = {
            1: "Annie", 2: "Olaf", 3: "Galio", 4: "Twisted Fate",
            5: "Xin Zhao", 6: "Urgot", 7: "LeBlanc", 8: "Vladimir",
            9: "Fiddlesticks", 10: "Kayle", 11: "Master Yi", 12: "Alistar",
            13: "Ryze", 14: "Sion", 15: "Sivir", 16: "Soraka",
            17: "Teemo", 18: "Tristana", 19: "Warwick", 20: "Nunu",
            21: "Miss Fortune", 22: "Ashe", 23: "Tryndamere", 24: "Jax",
            25: "Morgana", 26: "Zilean", 27: "Singed", 28: "Evelynn",
            29: "Twitch", 30: "Karthus", 31: "Cho'Gath", 32: "Amumu",
            33: "Rammus", 34: "Anivia", 35: "Shaco", 36: "Dr. Mundo",
            37: "Sona", 38: "Kassadin", 39: "Irelia", 40: "Janna",
            41: "Gangplank", 42: "Corki", 43: "Karma", 44: "Taric",
            45: "Veigar", 48: "Trundle", 50: "Swain", 51: "Caitlyn",
            53: "Blitzcrank", 54: "Malphite", 55: "Katarina", 56: "Nocturne",
            57: "Maokai", 58: "Renekton", 59: "Jarvan IV", 60: "Elise",
            61: "Orianna", 62: "Wukong", 63: "Brand", 64: "Lee Sin",
            67: "Vayne", 68: "Rumble", 69: "Cassiopeia", 72: "Skarner",
            74: "Heimerdinger", 75: "Nasus", 76: "Nidalee", 77: "Udyr",
            78: "Poppy", 79: "Gragas", 80: "Pantheon", 81: "Ezreal",
            82: "Mordekaiser", 83: "Yorick", 84: "Akali", 85: "Kennen",
            86: "Garen", 89: "Leona", 90: "Malzahar", 91: "Talon",
            92: "Riven", 96: "Kog'Maw", 98: "Shen", 99: "Lux",
            101: "Xerath", 102: "Shyvana", 103: "Ahri", 104: "Graves",
            105: "Fizz", 106: "Volibear", 107: "Rengar", 110: "Varus",
            111: "Nautilus", 112: "Viktor", 113: "Sejuani", 114: "Fiora",
            115: "Ziggs", 117: "Lulu", 119: "Draven", 120: "Hecarim",
            121: "Kha'Zix", 122: "Darius", 126: "Jayce", 127: "Lissandra",
            131: "Diana", 133: "Quinn", 134: "Syndra", 136: "Aurelion Sol",
            141: "Kayn", 142: "Zoe", 143: "Zyra", 145: "Kai'Sa",
            147: "Seraphine", 150: "Gnar", 154: "Zac", 157: "Yasuo",
            161: "Vel'Koz", 163: "Taliyah", 164: "Camille", 166: "Akshan",
            200: "Bel'Veth", 201: "Braum", 202: "Jhin", 203: "Kindred",
            221: "Zeri", 222: "Jinx", 223: "Tahm Kench", 234: "Viego",
            235: "Senna", 236: "Lucian", 238: "Zed", 240: "Kled",
            245: "Ekko", 246: "Qiyana", 254: "Vi", 266: "Aatrox",
            267: "Nami", 268: "Azir", 350: "Yuumi", 360: "Samira",
            412: "Thresh", 420: "Illaoi", 421: "Rek'Sai", 427: "Ivern",
            429: "Kalista", 432: "Bard", 497: "Rakan", 498: "Xayah",
            516: "Ornn", 517: "Sylas", 518: "Neeko", 523: "Aphelios",
            526: "Rell", 555: "Pyke", 711: "Vex", 777: "Yone",
            875: "Sett", 876: "Lillia", 887: "Gwen", 888: "Renata Glasc",
            895: "Nilah", 897: "K'Sante", 902: "Milio", 910: "Hwei",
            950: "Naafiri",
        }
        return champion_map.get(champion_id, f"Champion_{champion_id}")
    
    def calculate_optimal_items(self, player_champion, enemies):
        """Calculate optimal items based on enemy composition"""
        recommendations = {
            'core_items': [],
            'situational_items': [],
            'reasoning': []
        }
        
        # Analyze enemy team composition
        enemy_champions = [e['championName'] for e in enemies]
        enemy_champion_data = [e.get('championData', {}) for e in enemies]
        enemy_items = []
        for enemy in enemies:
            enemy_items.extend(enemy.get('items', []))
        
        # Determine damage type needed using real champion tags
        ap_heavy = self._count_ap_champions_by_tags(enemy_champion_data)
        ad_heavy = len(enemy_champions) - ap_heavy
        tank_count = self._count_tanks_by_tags(enemy_champion_data)
        
        # Basic recommendation logic
        if tank_count >= 2:
            # Need armor penetration
            item_id = 3036
            item = self.riot_api.get_item_by_id(item_id)
            recommendations['core_items'].append({
                'id': item_id,
                'name': item.get('name', 'Lord Dominik\'s Regards'),
                'image': self.riot_api.get_item_image_url(item_id),
                'reason': f'Enemy has {tank_count} tanks - armor penetration is crucial'
            })
            recommendations['reasoning'].append(f'Enemy team has {tank_count} tanks')
        
        if ap_heavy >= 3:
            # Need MR
            item_id = 3065
            item = self.riot_api.get_item_by_id(item_id)
            recommendations['situational_items'].append({
                'id': item_id,
                'name': item.get('name', 'Spirit Visage'),
                'image': self.riot_api.get_item_image_url(item_id),
                'reason': 'Enemy is AP-heavy - magic resistance recommended'
            })
            recommendations['reasoning'].append(f'Enemy team has {ap_heavy} AP champions')
        
        if ad_heavy >= 3:
            # Need Armor
            item_id = 3742
            item = self.riot_api.get_item_by_id(item_id)
            recommendations['situational_items'].append({
                'id': item_id,
                'name': item.get('name', 'Dead Man\'s Plate'),
                'image': self.riot_api.get_item_image_url(item_id),
                'reason': 'Enemy is AD-heavy - armor recommended'
            })
            recommendations['reasoning'].append(f'Enemy team has {ad_heavy} AD champions')
        
        # Check for healing
        healing_champs = self._has_heavy_healing(enemy_champions)
        if healing_champs:
            item_id = 3033
            item = self.riot_api.get_item_by_id(item_id)
            recommendations['core_items'].append({
                'id': item_id,
                'name': item.get('name', 'Mortal Reminder'),
                'image': self.riot_api.get_item_image_url(item_id),
                'reason': f'Grievous wounds needed for healing champions: {", ".join(healing_champs)}'
            })
        
        # Add generic strong items
        if not recommendations['core_items']:
            item_id = 3031
            item = self.riot_api.get_item_by_id(item_id)
            recommendations['core_items'].append({
                'id': item_id,
                'name': item.get('name', 'Infinity Edge'),
                'image': self.riot_api.get_item_image_url(item_id),
                'reason': 'Strong general damage option'
            })
        
        return recommendations
    
    def _count_ap_champions_by_tags(self, champion_data_list):
        """Count AP champions using Riot API tags"""
        ap_count = 0
        for champ_data in champion_data_list:
            tags = champ_data.get('tags', [])
            # Mages are typically AP champions
            if 'Mage' in tags:
                ap_count += 1
        return ap_count
    
    def _count_tanks_by_tags(self, champion_data_list):
        """Count tank champions using Riot API tags"""
        tank_count = 0
        for champ_data in champion_data_list:
            tags = champ_data.get('tags', [])
            if 'Tank' in tags:
                tank_count += 1
        return tank_count
    
    def _count_ap_champions(self, champions):
        """Count AP champions (simplified)"""
        ap_champs = [
            'Ahri', 'Annie', 'Azir', 'Brand', 'Cassiopeia', 'Diana', 'Ekko',
            'Fizz', 'Kassadin', 'Katarina', 'LeBlanc', 'Lissandra', 'Lux',
            'Malzahar', 'Orianna', 'Ryze', 'Syndra', 'Twisted Fate', 'Veigar',
            'Viktor', 'Vladimir', 'Xerath', 'Zoe', 'Zyra', 'Seraphine', 'Vex',
            'Hwei', 'Sylas', 'Neeko', 'Taliyah', 'Vel\'Koz', 'Aurelion Sol'
        ]
        return sum(1 for champ in champions if champ in ap_champs)
    
    def _count_tanks(self, champions):
        """Count tank champions (simplified)"""
        tanks = [
            'Alistar', 'Amumu', 'Braum', 'Cho\'Gath', 'Dr. Mundo', 'Galio',
            'Gragas', 'Leona', 'Malphite', 'Maokai', 'Nautilus', 'Nunu',
            'Ornn', 'Rammus', 'Sejuani', 'Shen', 'Sion', 'Tahm Kench',
            'Taric', 'Thresh', 'Zac', 'K\'Sante', 'Rell'
        ]
        return sum(1 for champ in champions if champ in tanks)
    
    def _has_heavy_healing(self, champions):
        """Check for champions with heavy healing"""
        healers = [
            'Aatrox', 'Dr. Mundo', 'Soraka', 'Sona', 'Vladimir', 'Warwick',
            'Yuumi', 'Maokai', 'Swain', 'Sylas', 'Volibear', 'Nami', 'Senna'
        ]
        return [champ for champ in champions if champ in healers]
