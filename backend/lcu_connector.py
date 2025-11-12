import requests
import base64
import psutil
import re
from urllib3.exceptions import InsecureRequestWarning

# Disable SSL warnings for LCU
requests.packages.urllib3.disable_warnings(category=InsecureRequestWarning)

class LCUConnector:
    def __init__(self):
        self.port = None
        self.auth_token = None
        self.base_url = None
        self.headers = None
        self._connected = False
    
    def connect(self):
        """Connect to the League Client by finding the process"""
        try:
            # Use pgrep to find LeagueClientUx process quickly
            import subprocess
            result = subprocess.run(
                ['pgrep', '-f', 'LeagueClientUx'],
                capture_output=True,
                text=True,
                timeout=2
            )
            
            if result.returncode != 0:
                # Process not found
                self._connected = False
                return False
            
            # Get first PID
            pids = result.stdout.strip().split('\n')
            if not pids or not pids[0]:
                self._connected = False
                return False
            
            pid = int(pids[0])
            proc = psutil.Process(pid)
            cmdline = proc.cmdline()
            cmdline_str = ' '.join(cmdline)
            
            # Find --app-port
            port_match = re.search(r'--app-port=(\d+)', cmdline_str)
            if port_match:
                self.port = port_match.group(1)
            
            # Find --remoting-auth-token
            token_match = re.search(r'--remoting-auth-token=([\w-]+)', cmdline_str)
            if token_match:
                token = token_match.group(1)
                self.auth_token = base64.b64encode(f'riot:{token}'.encode()).decode()
            
            if self.port and self.auth_token:
                self.base_url = f'https://127.0.0.1:{self.port}'
                self.headers = {
                    'Authorization': f'Basic {self.auth_token}'
                }
                self._connected = True
                print(f"✅ Connected to LCU on port {self.port}")
                return True
            
            self._connected = False
            return False
        
        except Exception as e:
            print(f"Error connecting to LCU: {e}")
            self._connected = False
            return False
    
    def is_connected(self):
        """Check if currently connected"""
        return self._connected
    
    def _make_request(self, endpoint, method='GET'):
        """Make a request to the LCU API"""
        if not self._connected:
            if not self.connect():
                return None
        
        try:
            url = f'{self.base_url}{endpoint}'
            response = requests.request(
                method,
                url,
                headers=self.headers,
                verify=False,
                timeout=5
            )
            
            if response.status_code == 200:
                return response.json()
            return None
        
        except Exception as e:
            print(f"Request error: {e}")
            return None
    
    def get_current_summoner(self):
        """Get current summoner information"""
        return self._make_request('/lol-summoner/v1/current-summoner')
    
    def get_active_game(self):
        """Get active game session data"""
        return self._make_request('/lol-gameflow/v1/session')
    
    def get_participant_items(self, summoner_name):
        """Get items for a specific participant (placeholder - would need spectator API)"""
        # In a real implementation, you'd use the spectator API or game stats API
        # For now, return empty list
        return []
    
    def get_game_stats(self):
        """Get in-game stats if available"""
        return self._make_request('/lol-gameflow/v1/gameflow-phase')
