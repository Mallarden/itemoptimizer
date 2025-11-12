# League of Legends Item Optimizer

A local web application that connects to your League of Legends game and provides optimal item recommendations based on enemy team composition and builds.

## 🎮 Features

- **Real-time Game Detection**: Automatically detects when you're in a game
- **Enemy Analysis**: Shows enemy champions and their current items
- **Smart Recommendations**: Suggests optimal items based on:
  - Enemy team composition (AP/AD/Tank heavy)
  - Champion healing capabilities
  - Armor penetration needs
  - Magic resistance requirements
- **Auto-refresh**: Updates every 5 seconds while in game
- **Beautiful UI**: Modern, dark-themed interface

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- Node.js 16 or higher
- League of Legends client installed

### Installation

1. **Install Backend Dependencies**

   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Install Frontend Dependencies**
   ```bash
   cd frontend
   npm install
   ```

### Running the Application

1. **Start the Backend Server** (Terminal 1)

   ```bash
   cd backend
   python app.py
   ```

   The API will start on `http://localhost:5000`

2. **Start the Frontend** (Terminal 2)

   ```bash
   cd frontend
   npm run dev
   ```

   The web app will open on `http://localhost:3000`

3. **Start League of Legends**
   - Launch the League client
   - Start a game (any mode)
   - The app will automatically detect your game and show recommendations

## 📖 How It Works

### Backend (Python/Flask)

- **LCU Connector**: Connects to the League Client Update (LCU) API by finding the client process and extracting authentication credentials
- **Item Optimizer**: Analyzes enemy team composition and suggests optimal items
- **REST API**: Provides endpoints for connection status, game data, and recommendations

### Frontend (React)

- **Real-time Updates**: Polls the backend every 5 seconds for fresh data
- **Responsive Design**: Works on any screen size
- **Visual Feedback**: Clear status indicators for connection and game state

## 🎯 API Endpoints

- `GET /api/status` - Check League client connection
- `GET /api/game-data` - Get current game information and enemy data
- `GET /api/recommendations` - Get optimal item recommendations

## 🔧 Customization

You can extend the item recommendation logic in `backend/item_optimizer.py`:

- Add more items to the database
- Modify the recommendation algorithm
- Add champion-specific builds
- Integrate with Riot's Data Dragon API for live item data

## ⚠️ Limitations

- The LCU API has limited spectator data during active games
- Item detection for enemies requires additional API endpoints (can be extended)
- Recommendations are based on simplified champion categorization
- Requires League client to be running

## 🛠️ Tech Stack

- **Backend**: Python, Flask, Flask-CORS
- **Frontend**: React, Vite
- **API**: League Client Update (LCU) API
- **Styling**: Custom CSS with modern gradients

## 📝 Future Improvements

- [ ] Integrate Riot Games API for complete item data
- [ ] Add champion-specific build paths
- [ ] Show enemy item completion progress
- [ ] Add rune recommendations
- [ ] Historical data and performance tracking
- [ ] Machine learning-based recommendations

## ⚖️ Legal

This project is not endorsed by Riot Games and does not reflect the views or opinions of Riot Games or anyone officially involved in producing or managing Riot Games properties. Riot Games and all associated properties are trademarks or registered trademarks of Riot Games, Inc.

## 📄 License

MIT License - feel free to use and modify!

---

Made with ⚔️ for League of Legends players
