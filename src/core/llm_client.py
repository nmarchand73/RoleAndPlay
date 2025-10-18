"""
Client LLM pour OpenAI et Anthropic
Wrapper unifié pour les différentes APIs
"""

import os
import json
import time
from typing import Dict, List, Optional, Any, Generator
from dataclasses import dataclass
from enum import Enum
import openai
from anthropic import Anthropic
import yaml
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()


class LLMProvider(Enum):
    """Fournisseurs LLM supportés"""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"


@dataclass
class LLMResponse:
    """Réponse standardisée du LLM"""
    content: str
    usage: Dict[str, int]
    model: str
    provider: str
    response_time: float


@dataclass
class LLMConfig:
    """Configuration du LLM"""
    provider: LLMProvider
    model: str
    max_tokens: int = 2000
    temperature: float = 0.8
    timeout: int = 30
    api_key: Optional[str] = None


class LLMClient:
    """Client unifié pour les LLM"""
    
    def __init__(self, config: LLMConfig):
        self.config = config
        self._setup_client()
    
    def _setup_client(self):
        """Initialise le client selon le provider"""
        if self.config.provider == LLMProvider.OPENAI:
            api_key = self.config.api_key or os.getenv('OPENAI_API_KEY')
            if not api_key:
                raise ValueError("OPENAI_API_KEY not found")
            self.client = openai.OpenAI(api_key=api_key)
            
        elif self.config.provider == LLMProvider.ANTHROPIC:
            api_key = self.config.api_key or os.getenv('ANTHROPIC_API_KEY')
            if not api_key:
                raise ValueError("ANTHROPIC_API_KEY not found")
            self.client = Anthropic(api_key=api_key)
        
        else:
            raise ValueError(f"Unsupported provider: {self.config.provider}")
    
    def chat_completion(self, messages: List[Dict[str, str]], 
                       system_prompt: Optional[str] = None,
                       stream: bool = False) -> LLMResponse:
        """
        Envoie une requête de chat completion
        """
        start_time = time.time()
        
        try:
            if self.config.provider == LLMProvider.OPENAI:
                response = self._openai_chat(messages, system_prompt, stream)
            else:
                response = self._anthropic_chat(messages, system_prompt, stream)
            
            response_time = time.time() - start_time
            
            return LLMResponse(
                content=response.content,
                usage=response.usage,
                model=self.config.model,
                provider=self.config.provider.value,
                response_time=response_time
            )
            
        except Exception as e:
            raise Exception(f"LLM request failed: {str(e)}")
    
    def _openai_chat(self, messages: List[Dict[str, str]], 
                    system_prompt: Optional[str], stream: bool) -> Any:
        """Chat completion OpenAI"""
        # Préparer les messages
        openai_messages = []
        if system_prompt:
            openai_messages.append({"role": "system", "content": system_prompt})
        openai_messages.extend(messages)
        
        # Appel API
        response = self.client.chat.completions.create(
            model=self.config.model,
            messages=openai_messages,
            max_tokens=self.config.max_tokens,
            temperature=self.config.temperature,
            stream=stream
        )
        
        if stream:
            return response  # Retourner le générateur pour streaming
        
        # Formater la réponse
        response.content = response.choices[0].message.content
        response.usage = {
            "prompt_tokens": response.usage.prompt_tokens,
            "completion_tokens": response.usage.completion_tokens,
            "total_tokens": response.usage.total_tokens
        }
        
        return response
    
    def _anthropic_chat(self, messages: List[Dict[str, str]], 
                       system_prompt: Optional[str], stream: bool) -> Any:
        """Chat completion Anthropic"""
        # Séparer les messages user/assistant
        user_messages = []
        for msg in messages:
            if msg["role"] == "user":
                user_messages.append(msg["content"])
            elif msg["role"] == "assistant":
                # Anthropic ne supporte pas les messages assistant dans l'input
                pass
        
        # Construire le prompt
        prompt = "\n\n".join(user_messages)
        
        # Appel API
        response = self.client.messages.create(
            model=self.config.model,
            max_tokens=self.config.max_tokens,
            temperature=self.config.temperature,
            system=system_prompt or "",
            messages=[{"role": "user", "content": prompt}]
        )
        
        # Formater la réponse
        response.content = response.content[0].text
        response.usage = {
            "prompt_tokens": response.usage.input_tokens,
            "completion_tokens": response.usage.output_tokens,
            "total_tokens": response.usage.input_tokens + response.usage.output_tokens
        }
        
        return response
    
    def stream_chat_completion(self, messages: List[Dict[str, str]], 
                              system_prompt: Optional[str] = None) -> Generator[str, None, None]:
        """
        Streaming chat completion
        """
        if self.config.provider == LLMProvider.OPENAI:
            response = self._openai_chat(messages, system_prompt, stream=True)
            for chunk in response:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        else:
            # Anthropic ne supporte pas le streaming dans cette version
            response = self._anthropic_chat(messages, system_prompt, stream=False)
            yield response.content
    
    def parse_structured_response(self, content: str) -> Dict[str, Any]:
        """
        Parse une réponse structurée JSON du LLM
        """
        try:
            # Chercher du JSON dans la réponse
            start_idx = content.find('{')
            end_idx = content.rfind('}') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = content[start_idx:end_idx]
                return json.loads(json_str)
            else:
                # Retourner la réponse comme texte narratif
                return {
                    "narrative": content,
                    "actions": [],
                    "scene_data": {}
                }
        except json.JSONDecodeError:
            # En cas d'erreur, retourner comme texte narratif
            return {
                "narrative": content,
                "actions": [],
                "scene_data": {}
            }


def create_llm_client_from_config(config_path: str = "config.yaml") -> LLMClient:
    """
    Crée un client LLM à partir du fichier de configuration
    """
    with open(config_path, 'r', encoding='utf-8') as f:
        config_data = yaml.safe_load(f)
    
    llm_config = config_data.get('llm', {})
    
    # Déterminer le provider
    provider_name = llm_config.get('provider', 'openai')
    provider = LLMProvider.OPENAI if provider_name == 'openai' else LLMProvider.ANTHROPIC
    
    # Créer la configuration
    config = LLMConfig(
        provider=provider,
        model=llm_config.get('model', 'gpt-4-turbo-preview'),
        max_tokens=llm_config.get('max_tokens', 2000),
        temperature=llm_config.get('temperature', 0.8),
        timeout=llm_config.get('timeout', 30)
    )
    
    return LLMClient(config)


# Instance globale (sera initialisée par l'app)
llm_client: Optional[LLMClient] = None


def get_llm_client() -> LLMClient:
    """Retourne l'instance globale du client LLM"""
    global llm_client
    if llm_client is None:
        llm_client = create_llm_client_from_config()
    return llm_client
