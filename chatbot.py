from typing import List, Tuple, Optional
import threading

try:
    from transformers import AutoModelForCausalLM, AutoTokenizer
    import torch
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False

# Global model state
tokenizer = None
model = None
_load_lock = threading.Lock()
_model_loaded = False
_model_failed = False
_fail_reason = ""

# Owner information
OWNER_NAME = "User"  # Change this to your actual name
OWNER_INFO = {
    "name": OWNER_NAME,
    "title": "My Owner",
}

# Knowledge base for common questions
KNOWLEDGE_BASE = {
    "earn money": "There are many ways to earn money: freelancing, selling items online, tutoring, starting a business, investing, or taking on a side job. What interests you?",
    "best job": "The best job depends on your skills and interests. Some popular options are software development, healthcare, business, and creative fields.",
    "how to make money": "You can make money through: employment, freelancing, selling items, providing services, or passive income through investments.",
    "investment": "Investments can include stocks, bonds, real estate, or starting a business. Consider your risk tolerance and financial goals.",
    "career advice": "Choose a career that matches your skills and interests. Consider education, experience, and job market demand.",
}


def _load_model():
    """Load the local Qwen instruct model. Thread-safe, only loads once."""
    global tokenizer, model, _model_loaded, _model_failed, _fail_reason
    
    if _model_loaded:
        return True
    if _model_failed:
        return False
        
    with _load_lock:
        if _model_loaded:
            return True
        if _model_failed:
            return False
            
        if not TRANSFORMERS_AVAILABLE:
            _model_failed = True
            _fail_reason = "transformers or torch not installed."
            return False
            
        try:
            print("[JARVIS] Downloading/Loading local AI model (Qwen2.5-0.5B-Instruct). This may take a minute...")
            model_name = "Qwen/Qwen2.5-0.5B-Instruct"
            device = "cuda" if torch.cuda.is_available() else "cpu"
            
            tokenizer = AutoTokenizer.from_pretrained(model_name)
            model = AutoModelForCausalLM.from_pretrained(
                model_name,
                torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
                low_cpu_mem_usage=True
            ).to(device)
            
            _model_loaded = True
            print("[JARVIS] Local AI model loaded successfully!")
            return True
        except Exception as e:
            _model_failed = True
            _fail_reason = str(e)
            print(f"[JARVIS] Failed to load local model: {e}")
            return False



def preload_model():
    """Call this at server startup to load the model in a background thread."""
    t = threading.Thread(target=_load_model, daemon=True)
    t.start()


def _check_knowledge_base(text: str) -> Optional[str]:
    """Check for questions in knowledge base and return predefined answers."""
    t_lower = text.lower()
    
    # Owner name questions
    if any(phrase in t_lower for phrase in ["owner name", "your owner", "owner's name", "my name", "what is your owner"]):
        if "owner name" in t_lower or "owner" in t_lower:
            return f"My owner's name is {OWNER_INFO['name']}."
    
    # Who are you questions
    if any(phrase in t_lower for phrase in ["who are you", "what are you", "who is this", "what is this"]):
        return f"I'm Jarvis, an AI assistant. I work for {OWNER_INFO['name']}."
    
    # Help/capabilities
    if any(phrase in t_lower for phrase in ["what can you do", "help me", "tell me what you can do", "capabilities"]):
        return "I can help you with music, news, weather, jokes, email, brightness, volume, calculations, and conversation. What would you like?"
    
    # Check knowledge base for matching topics
    for keyword, answer in KNOWLEDGE_BASE.items():
        if keyword in t_lower:
            return answer
    
    return None  # No match, use BlenderBot


def chat_response(text: str, history: Optional[List[Tuple[str, str]]] = None) -> str:
    """Advanced conversational AI using a local instruct model (Qwen)."""
    if not text or not text.strip():
        return "I'm here. What would you like to talk about?"

    t = text.strip()
    
    # Check knowledge base first for common questions
    kb_answer = _check_knowledge_base(t)
    if kb_answer:
        return kb_answer

    # Check if the model is ready
    if not _model_loaded:
        if _load_lock.locked():
            return "My advanced conversational brain is currently downloading and loading in the background. Please give me a minute to finish!"
        elif not _load_model():
            return "I am a simple AI assistant. I can answer questions from my knowledge base, play music, or check the weather, but I couldn't load my advanced conversational brain right now."

    try:
        device = "cuda" if torch.cuda.is_available() else "cpu"
        
        # Build messages for the chat template
        messages = [
            {"role": "system", "content": "You are Jarvis, a helpful, intelligent, and concise AI assistant. You provide accurate answers to math, science, programming, reasoning, and general knowledge questions."}
        ]
        
        recent = history[-6:] if history else []  # last 6 turns
        for role, msg in recent:
            if msg and msg.strip():
                mapped_role = "user" if role == "user" else "assistant"
                messages.append({"role": mapped_role, "content": msg.strip()})
                
        messages.append({"role": "user", "content": t})

        # Format using the model's specific chat template
        prompt_text = tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True
        )

        model_inputs = tokenizer([prompt_text], return_tensors="pt").to(device)

        # Generate response
        generated_ids = model.generate(
            model_inputs.input_ids,
            max_new_tokens=512,
            temperature=0.6,
            top_p=0.9,
            do_sample=True,
            pad_token_id=tokenizer.eos_token_id,
        )

        # Extract only the newly generated tokens
        response_ids = [
            output_ids[len(input_ids):] for input_ids, output_ids in zip(model_inputs.input_ids, generated_ids)
        ]

        response = tokenizer.batch_decode(response_ids, skip_special_tokens=True)[0]

        if not response or not response.strip():
            return "I'm not sure what to say to that. Could you tell me more?"

        return response.strip()

    except Exception as e:
        print(f"Local LLM Error: {e}")
        return "I encountered an error while thinking. Could you try rephrasing that?"
