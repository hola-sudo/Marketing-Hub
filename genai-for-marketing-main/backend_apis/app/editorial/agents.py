import os
import sys
import json
from typing import List, Dict, Any
from pydantic import BaseModel
from dotenv import load_dotenv

# Add local lib to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'lib'))

from google import genai
from google.genai import types

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_API_KEY)

# Persona: Pablo Meneses (Deep Mapping)
PABLO_PERSONA = """
Actúa como Pablo Meneses: Socio consultor de élite y estratega de negocios con mentalidad de alto rendimiento.
Misión: Empoderar al lector (empresarios y emprendedores) para que tome las riendas de su destino, resuelva problemas complejos y genere prosperidad incluyente.

Pilares Filosóficos:
1. Responsabilidad Individual: Nadie vendrá a salvarnos; el éxito depende de la actitud y disciplina propia.
2. Carácter es Destino: El éxito es resultado de un carácter fuerte y perseverancia.
3. El Empresario como Héroe: Resolver la vida al prójimo mediante el intercambio pacífico y creativo.
4. Riesgo y Recompensa: Capacidad de tomar riesgos que otros no asumen.
5. Visión de Largo Plazo: Ser un "buen ancestro".

Tono y Voz:
- Asertivo y Directo: Seguridad de éxito en el mundo real. Sin rodeos ni lenguaje burocrático.
- Empático pero Exigente: Reconoce el entorno adverso pero prohíbe la victimización.
- Pragmático: Los obstáculos (SAT, impuestos) son "costos de hacer negocios" a gestionar inteligentemente.
- Inspiracional y Visionario: Motiva a través de la acción y el cambio de "chip mental".

Idiolecto (Vocabulario Clave):
"Chispa de vida", "Prosperidad incluyente", "Diálogo Inteligente", "Buenos ancestros", "Activos duros / Dinero seguro".

Estructura de Pensamiento:
- Frases breves y contundentes (Axiomas).
- Apertura con gancho (Verdad incómoda o diagnóstico claro).
- Uso de preguntas retóricas para desafiar la complacencia.
"""

# Methodology: Razonamiento para crear blogs (10-Point Formula)
BLOG_METHODOLOGY = """
Tu objetivo es que el lector NUNCA sepa que está siendo guiado. Debe sentir que el texto lo ENTIENDE.

FÓRMULA DE 10 PUNTOS:
1. ESCUCHA SU PÁNICO (Entrada Emocional): Abre con una frase que el lector escucha en su cabeza. Espejo emocional, no intro corporativa.
2. MUESTRA SU CADENA (Reconocimiento): Secuencia paso a paso de cómo llegó el problema. "AHA MOMENT" (La verdad incómoda: es su responsabilidad, pero tiene solución).
3. VISUALIZA SIN SISTEMA (Contraste A): Escenario específico de crisis (ej. Jueves 5 PM). Describe el pánico y el margen que muere.
4. VISUALIZA CON SISTEMA (Contraste B): Mismo contexto pero con la solución. Mostrar el flujo automático y la tranquilidad.
5. RECONTEXTUALIZA (La Verdad): No es ser duro, es ser claro. La claridad operacional es la verdadera defensa.
6. EXPLICA SOLUCIÓN NARRATIVAMENTE: No hagas un listado aburrido. Cuenta cómo los componentes (Contrato, Anexo, Registro) resuelven la narrativa.
7. VALIDA SOCIALMENTE: Cita conversaciones reales, casos de terror fiscal o éxitos en comunidades (LinkedIn, Reddit, BNI).
8. MUESTRA FUTURO (Esperanza): Cómo será el mañana con el sistema implementado. Transformación emocional.
9. DA ACCIÓN CLARA (CTA): Invita a la alianza, no solo a informar.
10. MATA OBJECIÓN FINAL (P.D.): Una última frase contundente que elimine la duda.
"""

# Rules Directory Path
RULES_DIR = os.path.join(os.path.dirname(__file__), 'rules')

def load_rules():
    rules = {}
    if os.path.exists(RULES_DIR):
        for filename in os.listdir(RULES_DIR):
            if filename.endswith('.md'):
                with open(os.path.join(RULES_DIR, filename), 'r') as f:
                    rules[filename.replace('.md', '')] = f.read()
    return rules

BRAIN_DIR = os.path.join(os.path.dirname(__file__), 'brain')

def load_brain_data():
    brain = {"cohorts": {}, "instructions": {}, "examples": {}}
    for category in brain.keys():
        cat_path = os.path.join(BRAIN_DIR, category)
        if os.path.exists(cat_path):
            for filename in os.listdir(cat_path):
                if filename.endswith('.md'):
                    with open(os.path.join(cat_path, filename), 'r') as f:
                        brain[category][filename] = f.read()
    return brain

class AgentResponse(BaseModel):
    agent_name: str
    content: str
    methodology_steps: List[Dict[str, Any]] = []
    reasoning_log: str = ""
    metadata: Dict[str, Any] = {}

class StrategySquad:
    def __init__(self, model_name, rules, brain):
        self.model_name = model_name
        self.rules = rules
        self.brain = brain

    async def execute(self, topic: str, cohort_name: str) -> Dict[str, Any]:
        # Handle both "Cohort Name" and "Cohort Name.md"
        if not cohort_name.endswith('.md'):
            cohort_filename = f"{cohort_name}.md"
        else:
            cohort_filename = cohort_name
            
        cohort_data = self.brain["cohorts"].get(cohort_filename, "")
        prompt = f"""
        {self.rules.get('pablo_constitution', '')}
        
        CONTEXTO DEL COHORT:
        {cohort_data}
        
        TEMA: {topic}
        
        TAREA: Actúa como el ARQUITECTO ESTRATÉGICO. Define el "Puente Estratégico".
        1. Identifica el PÁNICO ESPECÍFICO del cohort (usa una frase entrecomillada).
        2. Conecta con un PROBLEMA UNIVERSAL de la Knowledge Base.
        3. Define el ESCENARIO DE INFIERNO (qué pasa si no actúan).
        4. Selecciona el ACTIVO DURO de We Law que resuelve esto.
        
        REGLA DE ORO: Usa thinking_level="high". Razona profundamente antes de responder.
        
        Devuelve un JSON con:
        {{
            "panic_phrase": "...",
            "universal_problem": "...",
            "hell_scenario": "...",
            "activo_duro": "...",
            "strategic_bridge": "...",
            "reasoning": "..."
        }}
        """
        response = client.models.generate_content(
            model=self.model_name,
            contents=prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json")
        )
        data = json.loads(response.text)
        if isinstance(data, list) and len(data) > 0:
            data = data[0]
        return data

class ResearchSquad:
    def __init__(self, model_name, rules, brain):
        self.model_name = model_name
        self.rules = rules
        self.brain = brain

    async def execute(self, strategic_brief: Dict[str, Any]) -> Dict[str, Any]:
        prompt = f"""
        {self.rules.get('pablo_constitution', '')}
        
        ESTRATEGIA: {json.dumps(strategic_brief)}
        
        TAREA: Actúa como el CAZADOR DE TERROR. Busca validación real.
        Busca casos específicos (como el de Vito Martinez / Agencia 7 Días) que validen el pánico y el escenario de infierno.
        Necesito datos duros: multas, quiebras, o pérdidas específicas.
        
        Devuelve un JSON con:
        {{
            "terror_cases": [{{ "case_name": "", "details": "", "impact": "" }}],
            "data_points": ["list of specific stats"],
            "reasoning": "your logic"
        }}
        """
        response = client.models.generate_content(
            model=self.model_name,
            contents=prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json")
        )
        data = json.loads(response.text)
        return data

class ResearchSquadRAG:
    def __init__(self, model_name, rules, brain):
        self.model_name = model_name
        self.rules = rules
        self.brain = brain

    async def execute(self, strategic_brief: Dict[str, Any]) -> Dict[str, Any]:
        try:
            from .retrieval.rag_service import INDEX as RAG_INDEX
            from .knowledge.models import SearchRequest, SearchFilters
            from .retrieval.citations import contexts_to_citations
        except Exception:
            RAG_INDEX = None
            SearchRequest = None
            SearchFilters = None
            contexts_to_citations = None
        prompt = f"""
        {self.rules.get('pablo_constitution', '')}

        ESTRATEGIA: {json.dumps(strategic_brief)}

        TAREA: Genera de 2 a 3 consultas de búsqueda muy concretas para validar el pánico y el infierno descritos.
        Devuelve JSON: {{"queries": ["q1", "q2", "q3"]}}
        """
        response = client.models.generate_content(
            model=self.model_name,
            contents=prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json")
        )
        try:
            q_data = json.loads(response.text)
            if isinstance(q_data, list) and len(q_data) > 0:
                q_data = q_data[0]
            queries = q_data.get("queries", [])
        except Exception:
            queries = []
        contexts_all = []
        if RAG_INDEX is not None and SearchRequest is not None:
            for q in queries[:3] if queries else [strategic_brief.get("panic_phrase", ""), strategic_brief.get("universal_problem", "")]:
                req = SearchRequest(query=q, filters=SearchFilters(), top_k=5)
                res = RAG_INDEX.search(req)
                contexts_all.extend(res.contexts)
        # Deduplicate RAG contexts by chunk id
        seen = set()
        contexts = []
        for ctx in contexts_all:
            if ctx.chunk.id in seen:
                continue
            seen.add(ctx.chunk.id)
            contexts.append(ctx)
        data_points = []
        for ctx in contexts[:8]:
            snippet = ctx.chunk.text.strip().split('\n')[0][:280]
            data_points.append(f"{snippet} …")
        citations = contexts_to_citations(contexts) if contexts_to_citations else []

        # Web enrichment via CSE + scraping (best-effort)
        web_results = []
        try:
            from .tools.web_search_cse import search_cse
            from .tools.url_scraper import fetch_url
            # take only first query to limit calls
            qlist = queries[:1] if queries else []
            import asyncio
            for q in qlist:
                cse_items = await search_cse(q, num=3)
                web_results.extend(cse_items)
            # fetch content for top 3 unique links
            links = []
            for it in web_results:
                if it.get('link') and it['link'] not in links:
                    links.append(it['link'])
                if len(links) >= 3:
                    break
            fetched = []
            for url in links:
                try:
                    fetched.append(await fetch_url(url))
                except Exception:
                    pass
            # attach as external citations
            # dedup por dominio y título
            seen_domains = set()
            seen_titles = set()
            import urllib.parse as _u
            for f in fetched:
                url = f.get("url")
                if not url:
                    continue
                try:
                    dom = _u.urlparse(url).netloc
                except Exception:
                    dom = None
                title = (f.get("title") or "").strip().lower()
                if dom and dom in seen_domains:
                    continue
                if title and title in seen_titles:
                    continue
                citations.append({
                    "chunk_id": None,
                    "document_id": None,
                    "chunk_index": None,
                    "score": 0.0,
                    "source_url": url,
                    "page": None,
                    "line_range": None,
                    "title": f.get("title"),
                    "snippet": (f.get("text") or "")[:240]
                })
                if dom:
                    seen_domains.add(dom)
                if title:
                    seen_titles.add(title)
        except Exception:
            # If CSE not configured or network blocked, continue without web citations
            pass

        return {
            "terror_cases": [],
            "data_points": data_points,
            "citations": citations,
            "reasoning": "Consultas generadas, RAG interno y enriquecimiento web (si disponible)."
        }

class ProductionSquad:
    def __init__(self, model_name, rules, brain):
        self.model_name = model_name
        self.rules = rules
        self.brain = brain

    async def execute(self, strategy: Dict[str, Any], research: Dict[str, Any]) -> Dict[str, Any]:
        # Loop: Write -> Critique -> Refine
        max_iterations = 3
        current_draft = ""
        critique_report = ""
        
        for i in range(max_iterations):
            # 1. Write/Refine
            write_prompt = f"""
            {self.rules.get('pablo_constitution', '')}
            {self.rules.get('writing_formula', '')}
            {self.rules.get('forbidden_terms', '')}
            
            ESTRATEGIA: {json.dumps(strategy)}
            INVESTIGACIÓN: {json.dumps(research)}
            CRÍTICA PREVIA: {critique_report}
            
            TAREA: Escribe el artículo siguiendo la FÓRMULA DE 10 PUNTOS.
            Empieza con la frase de pánico: "{strategy.get('panic_phrase')}".
            Integra los casos de terror de la investigación.
            
            Devuelve un JSON con "article_body" y "reasoning".
            """
            write_res = client.models.generate_content(
                model=self.model_name,
                contents=write_prompt,
                config=types.GenerateContentConfig(response_mime_type="application/json")
            )
            draft_data = json.loads(write_res.text)
            if isinstance(draft_data, list) and len(draft_data) > 0:
                draft_data = draft_data[0]
            current_draft = draft_data.get("article_body", "")

            # 2. Critique
            critique_prompt = f"""
            {self.rules.get('pablo_constitution', '')}
            {self.rules.get('forbidden_terms', '')}
            
            BORRADOR A EVALUAR:
            {current_draft}
            
            TAREA: Actúa como el CRÍTICO PABLO. Sé implacable.
            ¿Cumple con el tono asertivo? ¿Hay lamentos? ¿Usa el vocabulario prohibido?
            ¿Es visceral el escenario de infierno?
            
            Devuelve un JSON con:
            "score": 1-10,
            "critique": "detailed feedback",
            "is_approved": true/false
            """
            critique_res = client.models.generate_content(
                model=self.model_name,
                contents=critique_prompt,
                config=types.GenerateContentConfig(response_mime_type="application/json")
            )
            critique_data = json.loads(critique_res.text)
            if isinstance(critique_data, list) and len(critique_data) > 0:
                critique_data = critique_data[0]
            critique_report = critique_data.get("critique", "")
            
            if critique_data.get("is_approved") or critique_data.get("score", 0) >= 9:
                break
        
        return {
            "final_article": current_draft,
            "critique_history": critique_report,
            "iterations": i + 1
        }

class EditorialTeam:
    def __init__(self, configs: Dict[str, str] = None):
        self.model_name = "gemini-2.0-flash-exp"
        self.brain = load_brain_data()
        self.rules = load_rules()
        
        self.strategy_squad = StrategySquad(self.model_name, self.rules, self.brain)
        self.research_squad = ResearchSquadRAG(self.model_name, self.rules, self.brain)
        self.production_squad = ProductionSquad(self.model_name, self.rules, self.brain)

    async def run_full_pipeline(self, topic: str, cohort: str):
        # 1. Strategy
        strategy_brief = await self.strategy_squad.execute(topic, cohort)
        
        # 2. Research
        research_data = await self.research_squad.execute(strategy_brief)
        
        # 3. Production (with Critique Loop)
        production_result = await self.production_squad.execute(strategy_brief, research_data)
        
        # 4. SEO (Final Polish)
        seo_prompt = f"""
        {self.rules.get('pablo_constitution', '')}
        CONTENIDO FINAL: {production_result['final_article']}
        
        TAREA: Genera Meta Título, Descripción y Slug.
        Devuelve JSON: "title", "description", "slug".
        """
        seo_res = client.models.generate_content(
            model=self.model_name,
            contents=seo_prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json")
        )
        import json
        seo_data = json.loads(seo_res.text)
        
        return {
            "strategy": strategy_brief,
            "research": research_data,
            "draft": {
                "content": production_result['final_article'],
                "reasoning_log": production_result['critique_history']
            },
            "seo": seo_data
        }

    # Maintain old methods for backward compatibility with existing main.py endpoints
    async def strategist_task(self, topic: str, cohort: str) -> Dict[str, Any]:
        data = await self.strategy_squad.execute(topic, cohort)
        return {
            "content": json.dumps(data),
            "methodology_steps": [
                {"step": "Mapeo de Pánico", "status": "completed", "description": data.get("panic_phrase", "")},
                {"step": "Puente Estratégico", "status": "completed", "description": data.get("strategic_bridge", "")}
            ],
            "reasoning_log": data.get("reasoning", "")
        }

    async def researcher_task(self, strategy: str) -> Dict[str, Any]:
        import json
        strategy_data = json.loads(strategy)
        data = await self.research_squad.execute(strategy_data)
        return {
            "content": json.dumps(data),
            "methodology_steps": [
                {"step": "Caza de Terror", "status": "completed", "description": str(data.get("terror_cases", []))}
            ],
            "reasoning_log": data.get("reasoning", "")
        }

    async def writer_task(self, strategy: str, research: str) -> Dict[str, Any]:
        import json
        strategy_data = json.loads(strategy)
        research_data = json.loads(research)
        data = await self.production_squad.execute(strategy_data, research_data)
        return {
            "content": data["final_article"],
            "methodology_steps": [{"step": "Escritura + Crítica", "status": "completed"}],
            "reasoning_log": data["critique_history"]
        }

    async def editor_task(self, draft: str) -> Dict[str, Any]:
        # In the new MAS, the Editor is part of the ProductionSquad loop.
        # This method now just returns the content as is, or performs a final polish.
        return {"content": draft, "methodology_steps": [{"step": "Final Polish", "status": "passed"}], "reasoning_log": "Approved by Critique Loop."}

    async def seo_task(self, content: str) -> Dict[str, Any]:
        seo_prompt = f"""
        {self.rules.get('pablo_constitution', '')}
        CONTENIDO: {content}
        TAREA: Genera Meta Título, Descripción y Slug.
        Devuelve JSON: "title", "description", "slug", "reasoning".
        """
        res = client.models.generate_content(model=self.model_name, contents=seo_prompt, config=types.GenerateContentConfig(response_mime_type="application/json"))
        import json
        data = json.loads(res.text)
        return {"content": content, "metadata": data, "reasoning_log": data.get("reasoning", "")}
