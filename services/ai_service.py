import os
from openai import OpenAI
from typing import List, Dict, Any
import json

class AIService:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.client = OpenAI(api_key=self.api_key) if self.api_key else None
        self.model = "gpt-3.5-turbo" # Default model

    def is_available(self) -> bool:
        return self.client is not None

    async def get_chat_response(self, messages: List[Dict[str, str]], system_context: str = None) -> str:
        if not self.is_available():
            return "AI service is currently unavailable. Please check your API key configuration."

        full_messages = []
        if system_context:
            full_messages.append({"role": "system", "content": system_context})
        
        full_messages.extend(messages)

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=full_messages,
                temperature=0.7,
                max_tokens=500
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error communicating with AI: {str(e)}"

    async def analyze_energy_data(self, readings: Dict[str, Any], historical_data: List[Dict[str, Any]] = None) -> str:
        if not self.is_available():
            return "AI Analysis unavailable."

        context = f"""
        Current Energy Readings:
        - Solar: {readings.get('solar_kw')} kW
        - Wind: {readings.get('wind_kw')} kW
        - Battery SOC: {readings.get('battery_soc')}%
        - Grid Power: {readings.get('grid_kw')} kW
        - Total Load: {readings.get('load_kw')} kW
        - Renewable Percentage: {readings.get('renewable_pct')}%
        """

        prompt = f"""
        As an Energy Optimization Expert, analyze the following real-time data from GreenGrid AI and provide a concise, professional insight (max 3 sentences) and one actionable recommendation.
        {context}
        """

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.5
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Analysis error: {str(e)}"

ai_service = AIService()
