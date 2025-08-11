# QueryFlow

A modern chat application with AI-powered responses, inventory management, and knowledge base integration.

## Features

- 🤖 **AI Chat Interface**: Chat with local (Ollama) or cloud (OpenAI) LLM models
- 📚 **Knowledge Base Integration**: RAG (Retrieval-Augmented Generation) with document and inventory context
- 📦 **Inventory Management**: Full CRUD operations for inventory items with search functionality
- 🎨 **Modern UI**: Dark theme with responsive design and smooth animations
- 🔐 **Authentication**: Simple login system with session management
- ⚙️ **Configurable Agent**: Customizable system prompts for AI behavior
- 💾 **Data Persistence**: SQLite database with automatic initialization

## Media

### Screenshots
<!-- Add your screenshots here -->
<!-- Example:
![Login Screen](media/screenshots/login.png)
![Chat Interface](media/screenshots/chat.png)
![Inventory Management](media/screenshots/inventory.png)
![Settings Page](media/screenshots/settings.png)
-->

### Demo Video
<!-- Add your demo video here -->
<!-- Example:
[![QueryFlow Demo](media/demo-video-thumbnail.png)](https://youtube.com/watch?v=your-video-id)
-->

## Tech Stack

### Frontend
- **Framework**: Next.js 14 (React)
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **State Management**: React Context + localStorage
- **Markdown**: react-markdown with remark-gfm

### Backend
- **Framework**: FastAPI (Python)
- **Server**: Uvicorn (ASGI)
- **Database**: SQLite with SQLAlchemy ORM
- **LLM Integration**: Ollama (local) + OpenAI (cloud)
- **HTTP Client**: httpx for async requests

## Project Structure

```
queryflow/
├── client/                 # Next.js frontend
│   ├── app/               # App router pages
│   │   ├── api/           # API routes (proxies to backend)
│   │   ├── chat/          # Chat interface
│   │   ├── inventories/   # Inventory management
│   │   └── settings/      # Application settings
│   ├── components/        # Reusable React components
│   ├── context/           # React context providers
│   └── globals.css        # Global styles
├── server/                # FastAPI backend
│   ├── app/
│   │   ├── api/routes/    # API endpoints
│   │   ├── database/      # Database models and connection
│   │   ├── rag/           # RAG pipeline
│   │   └── services/      # LLM services
│   ├── requirements.txt   # Python dependencies
│   └── init_db.py         # Database initialization
├── media/                 # Screenshots and demo videos
│   ├── screenshots/       # Application screenshots
│   └── videos/            # Demo videos
└── README.md              # This file
```

## Quick Start

### Prerequisites

- Node.js 18+ and npm
- Python 3.11+
- Ollama (for local LLM models)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd queryflow
   ```

2. **Setup Backend**
   ```bash
   cd server
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   python init_db.py  # Initialize database with sample data
   ```

3. **Setup Frontend**
   ```bash
   cd ../client
   npm install
   ```

### Running the Application

1. **Start the Backend Server**
   ```bash
   cd server
   source .venv/bin/activate
   python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

2. **Start the Frontend Development Server**
   ```bash
   cd client
   npm run dev
   ```

3. **Access the Application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

### Default Credentials

- **Username**: kiran
- **Password**: jarvis

## Configuration

### Environment Variables

Create a `.env.local` file in the client directory:

```env
NEXT_PUBLIC_SERVER_URL=http://localhost:8000
```

### LLM Configuration

- **Local Models**: Automatically detects available Ollama models
- **Cloud Models**: Set `OPENAI_API_KEY` environment variable for OpenAI integration
- **Default**: Application defaults to local Ollama models

## Features in Detail

### Chat Interface
- Real-time streaming responses
- Markdown rendering for rich text
- Conversation history with sidebar navigation
- Toggle between direct LLM and knowledge base modes
- Customizable agent prompts

### Inventory Management
- Add, edit, delete inventory items
- Search functionality
- Tile-based display with categories
- Price display in Indian Rupees (₹)
- Integration with RAG for AI context

### Settings
- Model selection and configuration
- Agent prompt management
- System preferences
- Data management options

## API Endpoints

### Authentication
- `POST /api/auth/login` - User login

### Chat
- `POST /api/chat` - Send chat message with streaming response

### Models
- `GET /api/models/ollama/check` - Check Ollama availability
- `GET /api/models/ollama/list` - List available Ollama models

### Inventory
- `GET /api/inventory/` - List all inventory items
- `POST /api/inventory/` - Create new inventory item
- `GET /api/inventory/{id}` - Get specific inventory item
- `PUT /api/inventory/{id}` - Update inventory item
- `DELETE /api/inventory/{id}` - Delete inventory item
- `GET /api/inventory/search/{query}` - Search inventory items

## Development

### Adding New Features

1. **Backend**: Add routes in `server/app/api/routes/`
2. **Frontend**: Create components in `client/components/` and pages in `client/app/`
3. **Database**: Update models in `server/app/database/models.py`

### Code Style

- **Frontend**: TypeScript with strict mode, Tailwind CSS for styling
- **Backend**: Python with type hints, FastAPI for API design
- **Database**: SQLAlchemy ORM with SQLite

## Troubleshooting

### Common Issues

1. **Port Already in Use**
   ```bash
   # Kill processes on port 3000
   fuser -k 3000/tcp
   # Or use different port
   npm run dev -- -p 3010
   ```

2. **Ollama Not Running**
   - Ensure Ollama is installed and running
   - Check if models are available: `ollama list`

3. **Database Errors**
   - Run `python init_db.py` to reinitialize the database
   - Check SQLite file permissions

4. **Module Not Found Errors**
   - Reinstall dependencies: `pip install -r requirements.txt`
   - Clear Next.js cache: `rm -rf .next`

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For issues and questions, please create an issue in the repository.

## Adding Media to README

### Screenshots

1. **Take screenshots** of key application features:
   - Login screen
   - Main dashboard
   - Chat interface
   - Inventory management
   - Settings page

2. **Save screenshots** in `media/screenshots/` with descriptive names:
   ```
   media/screenshots/
   ├── login.png
   ├── dashboard.png
   ├── chat.png
   ├── inventory.png
   └── settings.png
   ```

3. **Add to README** by replacing the comment section:
   ```markdown
   ### Screenshots
   ![Login Screen](media/screenshots/login.png)
   ![Main Dashboard](media/screenshots/dashboard.png)
   ![Chat Interface](media/screenshots/chat.png)
   ![Inventory Management](media/screenshots/inventory.png)
   ![Settings Page](media/screenshots/settings.png)
   ```

### Demo Video

#### Option 1: YouTube Video
1. **Upload your demo video** to YouTube
2. **Create a thumbnail** image (1280x720px recommended)
3. **Save thumbnail** as `media/demo-video-thumbnail.png`
4. **Add to README**:
   ```markdown
   ### Demo Video
   [![QueryFlow Demo](media/demo-video-thumbnail.png)](https://youtube.com/watch?v=YOUR_VIDEO_ID)
   ```

#### Option 2: GitHub Video
1. **Upload video file** to `media/videos/` (GitHub supports .mp4, .mov, .webm)
2. **Add to README**:
   ```markdown
   ### Demo Video
   ![QueryFlow Demo](media/videos/demo.mp4)
   ```

#### Option 3: GIF Animation
1. **Create a GIF** showing key features in action
2. **Save as** `media/demo.gif`
3. **Add to README**:
   ```markdown
   ### Demo Video
   ![QueryFlow Demo](media/demo.gif)
   ```

### Best Practices

- **Image formats**: Use PNG for screenshots, JPG for photos, GIF for animations
- **Image sizes**: Keep screenshots under 1MB, videos under 10MB
- **Descriptive names**: Use clear, descriptive filenames
- **Alt text**: Always include descriptive alt text for accessibility
- **Responsive**: Consider how images look on different screen sizes
- **Quality**: Use high-quality images that showcase your application well

### Tools for Creating Media

- **Screenshots**: 
  - macOS: Cmd+Shift+4
  - Windows: Snipping Tool or Win+Shift+S
  - Linux: Screenshot tool or PrtScn
- **Screen Recording**:
  - macOS: QuickTime Player
  - Windows: Xbox Game Bar or OBS Studio
  - Linux: OBS Studio or SimpleScreenRecorder
- **GIF Creation**: 
  - GIPHY Capture
  - LICEcap
  - ScreenToGif
- **Video Editing**: 
  - DaVinci Resolve (free)
  - OpenShot (free)
  - Adobe Premiere Pro (paid)
