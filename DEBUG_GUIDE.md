# QueryFlow Debugging Guide

## 🐛 Debugging Chat Requests

### Key Breakpoint Locations

#### 1. **Chat Endpoint Entry Point**
**File**: `server/app/api/routes/chat.py`
**Line**: 18 - `async def chat_endpoint(request: Request, body: ChatRequest)`
- **Purpose**: Entry point for all chat requests
- **What to inspect**: `body` object (contains message, model, rag_only, etc.)

#### 2. **Request Body Validation**
**File**: `server/app/schemas/chat.py`
- **Purpose**: Validates incoming request structure
- **What to inspect**: Request payload structure

#### 3. **LLM Registry Resolution**
**File**: `server/app/api/routes/chat.py`
**Line**: 20 - `llm_registry = get_llm_registry(app)`
- **Purpose**: Gets the LLM client for the requested model
- **What to inspect**: Which client is being resolved

#### 4. **RAG Retrieval Phase**
**File**: `server/app/api/routes/chat.py`
**Line**: 28 - `retrieval = await run_retrieval(doc_store, body)`
- **Purpose**: Retrieves relevant context from documents
- **What to inspect**: Retrieved contexts and metrics

#### 5. **Message Building**
**File**: `server/app/api/routes/chat.py`
**Lines**: 40-47
- **Purpose**: Builds the final message array for LLM
- **What to inspect**: System prompt, context injection, user messages

#### 6. **RAG-Only Logic**
**File**: `server/app/api/routes/chat.py`
**Lines**: 50-58
- **Purpose**: Handles RAG-only mode when no context is found
- **What to inspect**: `body.rag_only`, `has_context`

#### 7. **Ollama Client Streaming**
**File**: `server/app/services/llm/ollama_client.py`
**Line**: 12 - `async def astream(...)`
- **Purpose**: Streams tokens from Ollama
- **What to inspect**: HTTP requests to Ollama, response parsing

#### 8. **Token Processing**
**File**: `server/app/services/llm/ollama_client.py`
**Lines**: 25-30
- **Purpose**: Parses streaming tokens from Ollama
- **What to inspect**: Raw JSON responses, token extraction

### 🔧 Setting Up Debugging

#### VS Code Configuration
Create `.vscode/launch.json`:

```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Debug QueryFlow Backend",
            "type": "python",
            "request": "launch",
            "program": "${workspaceFolder}/server/uvicorn_app.py",
            "args": [
                "app.main:app",
                "--host", "0.0.0.0",
                "--port", "8000",
                "--reload"
            ],
            "cwd": "${workspaceFolder}/server",
            "env": {
                "PYTHONPATH": "${workspaceFolder}/server"
            },
            "console": "integratedTerminal",
            "justMyCode": false
        }
    ]
}
```

#### PyCharm Configuration
1. Create a new Python configuration
2. Script path: `uvicorn`
3. Parameters: `app.main:app --host 0.0.0.0 --port 8000 --reload`
4. Working directory: `server/`
5. Environment variables: `PYTHONPATH=server/`

### 🎯 Debugging Workflow

1. **Set Breakpoints** at the key locations above
2. **Start Debugging** with your IDE's debugger
3. **Make a Chat Request** from the frontend
4. **Step Through** the code to inspect:
   - Request payload
   - LLM client resolution
   - RAG retrieval results
   - Message building
   - Ollama communication
   - Token streaming

### 🔍 Key Variables to Inspect

#### In Chat Endpoint:
- `body`: Complete request object
- `body.model`: Selected LLM model
- `body.rag_only`: RAG-only flag
- `body.messages`: User messages
- `retrieval.contexts`: Retrieved RAG contexts
- `messages`: Final message array sent to LLM

#### In Ollama Client:
- `data`: Request payload sent to Ollama
- `obj`: Raw JSON response from Ollama
- `token`: Extracted token content

### 🚨 Common Issues to Watch For

1. **422 Unprocessable Entity**: Check request schema validation
2. **Model Resolution**: Ensure model name matches config
3. **Ollama Connection**: Verify Ollama is running on port 11434
4. **RAG Context**: Check if documents are loaded in doc store
5. **Streaming**: Verify SSE format is correct

### 📝 Testing Commands

#### Test Backend Directly:
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Hello",
    "model": "ollama:qwen2.5:1.5b",
    "rag_only": false,
    "temperature": 0.7
  }'
```

#### Test Ollama Directly:
```bash
curl -X POST http://localhost:11434/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen2.5:1.5b",
    "messages": [{"role": "user", "content": "Hello"}],
    "stream": true
  }'
```

### 🎯 Quick Debug Checklist

- [ ] Backend running on port 8000
- [ ] Ollama running on port 11434
- [ ] Model `qwen2.5:1.5b` available in Ollama
- [ ] Breakpoints set at key locations
- [ ] Frontend making requests to correct URL
- [ ] Request payload matches expected schema
