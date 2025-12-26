import json
import os
from typing import List, Dict, Any
from .agents import EditorialTeam

class SEOEngine:
    def __init__(self):
        self.team = EditorialTeam()
        self.queue_file = "content_queue.json"
        self._init_queue()

    def _init_queue(self):
        if not os.path.exists(self.queue_file):
            with open(self.queue_file, 'w') as f:
                json.dump([], f)

    def get_queue(self) -> List[Dict[str, Any]]:
        with open(self.queue_file, 'r') as f:
            return json.load(f)

    def add_to_queue(self, opportunities: List[Dict[str, Any]]):
        queue = self.get_queue()
        for opp in opportunities:
            opp['status'] = 'pending'
            opp['id'] = f"kw_{len(queue) + 1}"
            queue.append(opp)
        with open(self.queue_file, 'w') as f:
            json.dump(queue, f, indent=4)

    async def discover_and_queue(self, seed_topic: str):
        result = await self.team.discover_keywords(seed_topic)
        self.add_to_queue(result['opportunities'])
        return result

    def get_performance_mock(self):
        """Mock data for Google Search Console integration"""
        return {
            "total_clicks": 1240,
            "total_impressions": 45000,
            "avg_position": 12.4,
            "top_keywords": [
                {"keyword": "auditoria sat medicos", "clicks": 450, "position": 2.1},
                {"keyword": "proteccion legal cirujanos", "clicks": 320, "position": 4.5},
                {"keyword": "evasión vs elusión fiscal", "clicks": 120, "position": 8.2}
            ]
        }
