"""Flask web interface for Jarvis AI Assistant."""

from flask import Flask, render_template, request, jsonify
import pickle
import os
import sys
from pathlib import Path

# Import Jarvis modules
from jarvis import (
    predict_intent, 
    handle_intent, 
    safe_speak,
    get_weather,
    open_google,
    open_youtube,
    play_music_on_spotify,
    play_local_music,
    play_music_on_youtube
)

app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False

# Load trained model and vectorizer
MODEL_PATH = 'model.pkl'
VECTORIZER_PATH = 'vectorizer.pkl'

try:
    with open(MODEL_PATH, 'rb') as f:
        model = pickle.load(f)
    with open(VECTORIZER_PATH, 'rb') as f:
        vectorizer = pickle.load(f)
    MODEL_LOADED = True
except Exception as e:
    print(f"Error loading model: {e}")
    model = None
    vectorizer = None
    MODEL_LOADED = False

# Conversation history
conversation_history = []


@app.route('/')
def index():
    """Serve the main chat interface."""
    return render_template('index.html')


@app.route('/api/chat', methods=['POST'])
def chat():
    """Process user input and return Jarvis response."""
    try:
        data = request.json
        user_input = data.get('message', '').strip()
        
        if not user_input:
            return jsonify({'error': 'Empty input'}), 400
        
        command = user_input.lower().strip()
        
        # Handle mode switching
        if command in {'exit', 'quit', 'bye', 'goodbye'}:
            response = 'Goodbye. Talk to you soon.'
            conversation_history.append(('user', user_input))
            conversation_history.append(('assistant', response))
            return jsonify({'response': response, 'action': 'exit'})
        
        if command == 'help':
            help_text = '''Available commands:
• "switch to text" / "switch to voice" : toggle input mode
• "exit" / "quit" / "bye" : close Jarvis
• "what can you do" : list capabilities
• Or just ask Jarvis anything!

Popular commands:
• "what's the weather in [city]"
• "play music"
• "open youtube"
• "tell me a joke"
• "get advice"
• "search [topic] on google"
• "what time is it"'''
            return jsonify({'response': help_text})
        
        if command == 'what can you do':
            capabilities = '''I can help you with:
🎵 Music - Play music on Spotify, YouTube, or locally
🌐 Web - Open Google, YouTube, and browse
🌤️ Weather - Get weather information for any location
😄 Entertainment - Tell jokes and give advice
🔊 Voice - Speak and listen (voice recognition)
⏰ Time - Tell you the current time and date
📰 News - Get latest news headlines
📚 Knowledge - Answer questions using Wikipedia
🎮 System Control - Adjust brightness, volume, etc.'''
            return jsonify({'response': capabilities})
        
        # Process intent with model
        if not MODEL_LOADED:
            return jsonify({'error': 'Model not loaded'}), 500
        
        intent, confidence = predict_intent(user_input, model, vectorizer)
        result = handle_intent(intent, user_input, confidence)
        
        # Add to conversation history
        conversation_history.append(('user', user_input))
        conversation_history.append(('assistant', result))
        
        return jsonify({
            'response': result,
            'intent': intent,
            'confidence': float(confidence)
        })
    
    except Exception as e:
        print(f"Error in chat: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/status', methods=['GET'])
def status():
    """Check if Jarvis is ready."""
    return jsonify({
        'status': 'ready',
        'model_loaded': MODEL_LOADED,
        'conversation_length': len(conversation_history)
    })


@app.route('/api/history', methods=['GET'])
def get_history():
    """Get conversation history."""
    return jsonify({'history': conversation_history})


@app.route('/api/clear', methods=['POST'])
def clear_history():
    """Clear conversation history."""
    global conversation_history
    conversation_history = []
    return jsonify({'status': 'cleared'})


if __name__ == '__main__':
    print("Jarvis Web Interface starting...")
    print("Open your browser to: http://localhost:5000")
    
    # Pre-load the local LLM in a background thread
    from chatbot import preload_model
    preload_model()
    
    app.run(debug=False, host='0.0.0.0', port=5000)
