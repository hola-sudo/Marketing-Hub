import asyncio
import json
from agents import EditorialTeam

async def test_pipeline():
    team = EditorialTeam()
    topic = "La trampa de los contratos de obra pública sin anexo de ajuste de costos"
    cohort = "Empresarios de la Construcción"
    
    try:
        print(f"Starting pipeline for topic: {topic}")
        result = await team.run_full_pipeline(topic, cohort)
        print("Pipeline Result:")
        print(json.dumps(result, indent=2))
    except Exception as e:
        print(f"Pipeline Failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_pipeline())
