# AnasFlow MVP - GoHighLevel Integration
# File: backend/app/ghl_service.py

import httpx
from typing import List, Dict, Optional
from datetime import datetime
import os

GHL_API_BASE = os.getenv("GHL_API_BASE_URL", "https://rest.gohighlevel.com/v2")


class GoHighLevelService:
    """Service for interacting with GoHighLevel API"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Version": "2021-07-28",
            "Content-Type": "application/json"
        }
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def test_connection(self) -> bool:
        """Test if API key is valid"""
        try:
            response = await self.client.get(
                f"{GHL_API_BASE}/locations",
                headers=self.headers
            )
            return response.status_code == 200
        except Exception as e:
            print(f"Connection test failed: {e}")
            return False
    
    async def get_locations(self) -> List[Dict]:
        """
        Get all locations (sub-accounts) for agency.
        
        GHL API: GET /locations
        Docs: https://highlevel.stoplight.io/docs/integrations/
        
        Returns:
            List of location objects with id, name, email, etc.
        """
        try:
            response = await self.client.get(
                f"{GHL_API_BASE}/locations",
                headers=self.headers
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get("locations", [])
            else:
                print(f"Error fetching locations: {response.status_code}")
                return []
                
        except Exception as e:
            print(f"Exception fetching locations: {e}")
            return []
    
    async def get_conversations(self, location_id: str, limit: int = 100) -> List[Dict]:
        """
        Get conversations for a specific location (sub-account).
        
        GHL API: GET /conversations?locationId={locationId}
        
        Args:
            location_id: GHL location ID
            limit: Max conversations to fetch (default 100)
            
        Returns:
            List of conversation objects
        """
        try:
            response = await self.client.get(
                f"{GHL_API_BASE}/conversations",
                headers=self.headers,
                params={
                    "locationId": location_id,
                    "limit": limit
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get("conversations", [])
            else:
                return []
                
        except Exception as e:
            print(f"Exception fetching conversations: {e}")
            return []
    
    async def get_workflows(self, location_id: str) -> List[Dict]:
        """
        Get workflows (automation agents) for a location.
        
        GHL API: GET /workflows?locationId={locationId}
        
        Returns:
            List of workflow objects
        """
        try:
            response = await self.client.get(
                f"{GHL_API_BASE}/workflows",
                headers=self.headers,
                params={"locationId": location_id}
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get("workflows", [])
            else:
                return []
                
        except Exception as e:
            print(f"Exception fetching workflows: {e}")
            return []
    
    async def discover_agents(self, location_id: str) -> Dict:
        """
        Discover all AI agents for a location.
        
        This is AnasFlow's custom logic to identify "agents" from GHL resources:
        - Conversation AI: Detected from conversations with specific patterns
        - Voice AI: Detected from phone numbers with AI enabled
        - Review AI: Detected from review management settings
        - Workflows: Direct from workflow API
        
        Returns:
            Dict with agent types and their details
        """
        agents = {
            "chatbots": [],
            "voice_agents": [],
            "workflows": [],
            "review_ai": []
        }
        
        # Get workflows (these are direct agents)
        workflows = await self.get_workflows(location_id)
        agents["workflows"] = [
            {
                "id": wf.get("id"),
                "name": wf.get("name"),
                "status": wf.get("status"),
                "type": "workflow"
            }
            for wf in workflows
        ]
        
        # Get conversations to infer chatbots
        # (In production, you'd use GHL's Conversation AI API endpoints)
        conversations = await self.get_conversations(location_id, limit=10)
        
        # Simple heuristic: If location has conversations, assume chatbot exists
        if len(conversations) > 0:
            agents["chatbots"].append({
                "id": f"chatbot_{location_id}",
                "name": "Conversation AI",
                "status": "active",
                "type": "chatbot",
                "channels": ["website", "instagram", "facebook"],
                "conversations_today": len([c for c in conversations if self._is_today(c.get("dateAdded"))])
            })
        
        # TODO: Add Voice AI detection (requires phone number API)
        # TODO: Add Review AI detection (requires review management API)
        
        return agents
    
    def _is_today(self, date_str: str) -> bool:
        """Check if date string is today"""
        try:
            date = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
            return date.date() == datetime.utcnow().date()
        except:
            return False
    
    async def close(self):
        """Close HTTP client"""
        await self.client.aclose()


# Example usage (for testing)
async def test_ghl_service():
    """Test function"""
    api_key = "your_ghl_api_key_here"
    service = GoHighLevelService(api_key)
    
    # Test connection
    connected = await service.test_connection()
    print(f"Connected: {connected}")
    
    if connected:
        # Get locations
        locations = await service.get_locations()
        print(f"Found {len(locations)} locations")
        
        for loc in locations[:1]:  # Test first location
            print(f"\nLocation: {loc.get('name')}")
            agents = await service.discover_agents(loc.get('id'))
            print(f"Agents: {agents}")
    
    await service.close()


# Run test if executed directly
if __name__ == "__main__":
    import asyncio
    asyncio.run(test_ghl_service())
