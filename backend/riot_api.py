import requests
import os
from dotenv import load_dotenv

load_dotenv()

class RiotAPI:
    def __init__(self):
        self.api_key = os.getenv('RIOT_API_KEY')
        self.headers = {
            'X-Riot-Token': self.api_key
        }
        self.base_url = 'https://na1.api.riotgames.com'  # Change region if needed
        self.ddragon_url = 'https://ddragon.leagueoflegends.com'
        self.current_version = '14.20.1'  # Set a default version
        self.champions = {}
        self.items = {}
        self._initialized = False
    
    def ensure_initialized(self):
        """Lazy load champion and item data"""
        if not self._initialized:
            try:
                self.current_version = self._get_latest_version()
                self.champions = self._load_champions()
                self.items = self._load_items()
                self._initialized = True
                print(f"✅ Loaded {len(self.champions)} champions and {len(self.items)} items")
            except Exception as e:
                print(f"⚠️ Warning: Could not load game data: {e}")
                self._initialized = True  # Mark as initialized even if failed
    
    def _get_latest_version(self):
        """Get the latest game version"""
        try:
            response = requests.get(f'{self.ddragon_url}/api/versions.json')
            if response.status_code == 200:
                versions = response.json()
                return versions[0]
            return '13.24.1'  # Fallback version
        except:
            return '13.24.1'
    
    def _load_champions(self):
        """Load champion data from Data Dragon"""
        try:
            url = f'{self.ddragon_url}/cdn/{self.current_version}/data/en_US/champion.json'
            response = requests.get(url)
            if response.status_code == 200:
                data = response.json()
                # Create mapping of champion ID to champion data
                champions = {}
                for champ_name, champ_data in data['data'].items():
                    champ_id = int(champ_data['key'])
                    champions[champ_id] = {
                        'id': champ_id,
                        'name': champ_data['name'],
                        'key': champ_data['id'],
                        'title': champ_data['title'],
                        'tags': champ_data['tags']
                    }
                return champions
            return {}
        except Exception as e:
            print(f"Error loading champions: {e}")
            return {}
    
    def _load_items(self):
        """Load item data from Data Dragon"""
        try:
            url = f'{self.ddragon_url}/cdn/{self.current_version}/data/en_US/item.json'
            response = requests.get(url)
            if response.status_code == 200:
                data = response.json()
                items = {}
                for item_id, item_data in data['data'].items():
                    items[int(item_id)] = {
                        'id': int(item_id),
                        'name': item_data['name'],
                        'description': item_data.get('description', ''),
                        'gold': item_data.get('gold', {}),
                        'tags': item_data.get('tags', []),
                        'stats': item_data.get('stats', {})
                    }
                return items
            return {}
        except Exception as e:
            print(f"Error loading items: {e}")
            return {}
    
    def get_summoner_by_name(self, summoner_name, region='na1'):
        """Get summoner information by name"""
        try:
            url = f'https://{region}.api.riotgames.com/lol/summoner/v4/summoners/by-name/{summoner_name}'
            response = requests.get(url, headers=self.headers)
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            print(f"Error getting summoner: {e}")
            return None
    
    def get_active_game(self, summoner_id, region='na1'):
        """Get active game for a summoner"""
        try:
            url = f'https://{region}.api.riotgames.com/lol/spectator/v4/active-games/by-summoner/{summoner_id}'
            response = requests.get(url, headers=self.headers)
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            print(f"Error getting active game: {e}")
            return None
    
    def get_champion_by_id(self, champion_id):
        """Get champion information by ID"""
        self.ensure_initialized()
        return self.champions.get(champion_id, {
            'id': champion_id,
            'name': f'Champion_{champion_id}',
            'tags': []
        })
    
    def get_item_by_id(self, item_id):
        """Get item information by ID"""
        self.ensure_initialized()
        return self.items.get(item_id, {
            'id': item_id,
            'name': f'Item_{item_id}',
            'tags': []
        })
    
    def get_champion_image_url(self, champion_key):
        """Get champion square image URL"""
        return f'{self.ddragon_url}/cdn/{self.current_version}/img/champion/{champion_key}.png'
    
    def get_item_image_url(self, item_id):
        """Get item image URL"""
        return f'{self.ddragon_url}/cdn/{self.current_version}/img/item/{item_id}.png'
