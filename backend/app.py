from flask import Flask, jsonify
from flask_cors import CORS
import requests
import base64
import psutil
import os
from lcu_connector import LCUConnector
from item_optimizer import ItemOptimizer
from riot_api import RiotAPI

app = Flask(__name__)
CORS(app)

lcu = LCUConnector()
riot_api = RiotAPI()
optimizer = ItemOptimizer(riot_api)

@app.route('/api/status', methods=['GET'])
def get_status():
    """Check if League client is running and connected"""
    try:
        # Try to connect with a quick check
        connected = lcu.connect()
        if connected:
            return jsonify({
                'connected': True,
                'message': 'Connected to League client'
            }), 200
        else:
            return jsonify({
                'connected': False,
                'message': 'League client not found. Please start League of Legends.'
            }), 200
    except Exception as e:
        print(f"Status check error: {e}")
        return jsonify({
            'connected': False,
            'message': f'Error: {str(e)}'
        }), 200

@app.route('/api/game-data', methods=['GET'])
def get_game_data():
    """Get current game data including enemy champions and builds"""
    try:
        if not lcu.is_connected():
            return jsonify({'error': 'Not connected to League client'}), 400
        
        # Get active game data
        game_data = lcu.get_active_game()
        if not game_data:
            return jsonify({'inGame': False, 'message': 'Not in an active game'})
        
        # Parse game data
        current_player = lcu.get_current_summoner()
        player_team = None
        enemies = []
        allies = []
        
        for participant in game_data.get('participants', []):
            summoner_name = participant.get('summonerName', 'Unknown')
            champion_id = participant.get('championId', 0)
            champion_data = riot_api.get_champion_by_id(champion_id)
            champion_name = champion_data.get('name', 'Unknown')
            team = participant.get('team', '')
            
            player_data = {
                'summonerName': summoner_name,
                'championId': champion_id,
                'championName': champion_name,
                'championKey': champion_data.get('key', ''),
                'championImage': riot_api.get_champion_image_url(champion_data.get('key', '')),
                'team': team
            }
            
            # Identify player's team
            if summoner_name == current_player.get('displayName'):
                player_team = team
                player_data['isPlayer'] = True
            
            if team == '100':
                allies.append(player_data) if player_team == '100' else enemies.append(player_data)
            else:
                allies.append(player_data) if player_team == '200' else enemies.append(player_data)
        
        # Get enemy builds (items they currently have)
        for enemy in enemies:
            items = lcu.get_participant_items(enemy['summonerName'])
            item_details = []
            for item_id in items:
                item_data = riot_api.get_item_by_id(item_id)
                item_details.append({
                    'id': item_id,
                    'name': item_data.get('name', f'Item {item_id}'),
                    'image': riot_api.get_item_image_url(item_id)
                })
            enemy['items'] = item_details
        
        return jsonify({
            'inGame': True,
            'player': current_player,
            'playerTeam': player_team,
            'enemies': enemies,
            'allies': allies,
            'gameMode': game_data.get('gameMode', 'Unknown')
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/recommendations', methods=['GET'])
def get_recommendations():
    """Get optimal item recommendations based on enemy team"""
    try:
        if not lcu.is_connected():
            return jsonify({'error': 'Not connected to League client'}), 400
        
        game_data = lcu.get_active_game()
        if not game_data:
            return jsonify({'error': 'Not in an active game'}), 400
        
        # Get player champion
        current_player = lcu.get_current_summoner()
        player_champion = None
        enemies = []
        
        for participant in game_data.get('participants', []):
            summoner_name = participant.get('summonerName', 'Unknown')
            champion_id = participant.get('championId', 0)
            
            champion_data = riot_api.get_champion_by_id(champion_id)
            champion_name = champion_data.get('name', 'Unknown')
            
            if summoner_name == current_player.get('displayName'):
                player_champion = champion_name
            else:
                # Check if enemy team
                items = lcu.get_participant_items(summoner_name)
                enemies.append({
                    'championName': champion_name,
                    'championData': champion_data,
                    'items': items
                })
        
        if not player_champion:
            return jsonify({'error': 'Could not identify player champion'}), 400
        
        # Calculate optimal items
        recommendations = optimizer.calculate_optimal_items(player_champion, enemies)
        
        return jsonify({
            'playerChampion': player_champion,
            'recommendations': recommendations
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("🎮 League of Legends Item Optimizer API")
    print("📡 Server starting on http://localhost:5000")
    print("🔗 Make sure League of Legends client is running!")
    app.run(debug=True, port=5000)
