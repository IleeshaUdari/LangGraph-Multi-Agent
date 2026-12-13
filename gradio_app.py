import os
import sys
import json
import asyncio
from datetime import datetime, timezone
from typing import List, Dict, Any

from dotenv import load_dotenv
import httpx
import gradio as gr

# Load environment variables
load_dotenv()

# Add workspace subdirectories to sys.path for modular imports
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
MULTI_AGENT_DIR = os.path.join(ROOT_DIR, "langgraph-multi-agent", "multi_agent_system")
RAG_DIR = os.path.join(ROOT_DIR, "langgraph-implementation")
CRYPTO_API_DIR = os.path.join(ROOT_DIR, "crypto_analysis_api")

for p in [ROOT_DIR, MULTI_AGENT_DIR, RAG_DIR, CRYPTO_API_DIR]:
    if p not in sys.path:
        sys.path.insert(0, p)

# Import LangGraph Multi-Agent Service
try:
    from app.services.agent_service import agent_service
    from app.models.agent_models import AgentName
    MULTI_AGENT_AVAILABLE = True
except Exception as e:
    print(f"Warning: Multi-Agent import error: {e}")
    MULTI_AGENT_AVAILABLE = False

# Import Adaptive RAG
try:
    from adaptive_rag_system import adaptive_rag, vector_store, embedding_model
    RAG_AVAILABLE = True
except Exception as e:
    print(f"Warning: Adaptive RAG import error: {e}")
    RAG_AVAILABLE = False

# Import OpenAI & Tavily tools
from langchain_openai import ChatOpenAI
from langchain_tavily import TavilySearch
from pinecone import Pinecone

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
COINGECKO_URL = os.getenv("COINGECKO_URL", "https://api.coingecko.com/api/v3/coins/markets")
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY", "")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")


# ==============================================================================
# Helper Functions
# ==============================================================================

def mask_key(key: str) -> str:
    if not key:
        return "Not Set"
    if len(key) <= 10:
        return "********"
    return f"{key[:6]}...{key[-4:]}"


def check_api_status() -> str:
    """Check connectivity and readiness of all 4 configured services."""
    statuses = []

    # 1. OpenAI
    if OPENAI_API_KEY:
        try:
            llm = ChatOpenAI(model="gpt-4o-mini", max_tokens=5, timeout=10)
            res = llm.invoke("ping")
            statuses.append(f"🟢 **OpenAI API**: Active & Connected (`gpt-4o-mini`) [Key: `{mask_key(OPENAI_API_KEY)}`]")
        except Exception as e:
            statuses.append(f"🔴 **OpenAI API**: Error ({e})")
    else:
        statuses.append("⚪ **OpenAI API**: Missing Key")

    # 2. CoinGecko
    if COINGECKO_URL:
        try:
            resp = httpx.get(
                COINGECKO_URL,
                params={"vs_currency": "usd", "ids": "bitcoin", "per_page": 1},
                timeout=8,
                headers={"accept": "application/json"}
            )
            if resp.status_code == 200:
                statuses.append(f"🟢 **CoinGecko Endpoint**: Live (HTTP 200) [`{COINGECKO_URL}`]")
            else:
                statuses.append(f"🟡 **CoinGecko Endpoint**: HTTP {resp.status_code}")
        except Exception as e:
            statuses.append(f"🔴 **CoinGecko Endpoint**: Error ({e})")
    else:
        statuses.append("⚪ **CoinGecko Endpoint**: Not configured")

    # 3. Pinecone
    if PINECONE_API_KEY:
        try:
            pc = Pinecone(api_key=PINECONE_API_KEY)
            indexes = [i.name for i in pc.list_indexes()]
            stats_str = ""
            if "hrdocument" in indexes:
                idx = pc.Index("hrdocument")
                stats = idx.describe_index_stats()
                stats_str = f" | Total vectors: {stats.get('total_vector_count', 0)}"
            statuses.append(f"🟢 **Pinecone DB**: Connected (Indexes: {', '.join(indexes)}{stats_str}) [Key: `{mask_key(PINECONE_API_KEY)}`]")
        except Exception as e:
            statuses.append(f"🔴 **Pinecone DB**: Error ({e})")
    else:
        statuses.append("⚪ **Pinecone DB**: Missing Key")

    # 4. Tavily
    if TAVILY_API_KEY:
        try:
            t = TavilySearch(max_results=1)
            t.invoke("test")
            statuses.append(f"🟢 **Tavily Web Search**: Active & Verified [Key: `{mask_key(TAVILY_API_KEY)}`]")
        except Exception as e:
            statuses.append(f"🔴 **Tavily Web Search**: Error ({e})")
    else:
        statuses.append("⚪ **Tavily Web Search**: Missing Key")

    return "\n\n".join(statuses)


# ==============================================================================
# Tab 1: LangGraph Multi-Agent Chatbot
# ==============================================================================

async def run_multi_agent_chat(user_message: str, history: list):
    if not user_message or not user_message.strip():
        return "", history, "⚠️ Please enter a question.", ""

    history = history or []
    history.append({"role": "user", "content": user_message})

    if not MULTI_AGENT_AVAILABLE:
        bot_response = "❌ LangGraph Multi-Agent module is not loaded."
        history.append({"role": "assistant", "content": bot_response})
        return "", history, "Error", ""

    try:
        resp = await agent_service.ask(user_message)
        agent_name = resp.selected_agent.value if hasattr(resp.selected_agent, "value") else str(resp.selected_agent)
        reason = resp.routing_reason

        agent_badge = {
            "crypto_agent": "💰 Crypto Specialist Agent",
            "car_analyzer_agent": "🚗 Automotive Specialist Agent",
            "general_agent": "🌐 General Knowledge & Web Agent"
        }.get(agent_name, f"🤖 Agent: {agent_name}")

        formatted_answer = (
            f"### {agent_badge}\n\n"
            f"> **Routing Reason:** *{reason}*\n\n"
            f"---\n\n"
            f"{resp.answer}"
        )

        history.append({"role": "assistant", "content": formatted_answer})
        return "", history, f"✅ Handled by: {agent_name}", reason
    except Exception as e:
        error_msg = f"❌ Error during multi-agent execution: {str(e)}"
        history.append({"role": "assistant", "content": error_msg})
        return "", history, "Execution Failed", str(e)


# ==============================================================================
# Tab 2: Crypto Market Analyzer
# ==============================================================================

async def analyze_crypto_markets(coin_ids_text: str, vs_currency: str):
    if not coin_ids_text or not coin_ids_text.strip():
        return "⚠️ Please enter at least one coin ID (e.g. bitcoin, ethereum)", []

    coin_ids = [c.strip().lower() for c in coin_ids_text.split(",") if c.strip()]
    if not coin_ids:
        return "⚠️ Invalid coin IDs provided.", []

    url = os.getenv("COINGECKO_URL", "https://api.coingecko.com/api/v3/coins/markets")
    params = {
        "vs_currency": vs_currency.lower(),
        "ids": ",".join(coin_ids),
        "order": "market_cap_desc",
        "per_page": 50,
        "page": 1,
        "sparkline": "false"
    }

    try:
        async with httpx.AsyncClient(timeout=20) as client:
            resp = await client.get(url, params=params, headers={"accept": "application/json"})
            resp.raise_for_status()
            market_data = resp.json()
    except Exception as e:
        return f"❌ Failed to fetch CoinGecko market data: {str(e)}", []

    if not market_data:
        return f"⚠️ No coin data returned for: {coin_ids_text}. Check if coin IDs are correct (e.g. 'bitcoin' not 'BTC').", []

    # Build summary table rows
    table_rows = []
    for item in market_data:
        name = item.get("name", "Unknown")
        symbol = item.get("symbol", "").upper()
        price = item.get("current_price", 0)
        change_24h = item.get("price_change_percentage_24h", 0) or 0
        market_cap = item.get("market_cap", 0)
        high_24h = item.get("high_24h", 0)
        low_24h = item.get("low_24h", 0)

        change_formatted = f"+{change_24h:.2f}%" if change_24h >= 0 else f"{change_24h:.2f}%"
        table_rows.append([
            f"{name} ({symbol})",
            f"{price:,.4f}" if price < 1 else f"{price:,.2f}",
            change_formatted,
            f"{market_cap:,.0f}",
            f"{high_24h:,.2f}",
            f"{low_24h:,.2f}"
        ])

    # Invoke LLM for professional market analysis
    try:
        from crypto_analysis_api.crypto_models import CryptoAnalysisResponse
        from langchain_core.prompts import ChatPromptTemplate

        llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.2).with_structured_output(CryptoAnalysisResponse)
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a senior cryptocurrency market analyst. Provide insightful analysis based on the live data."),
            ("human", "Live CoinGecko Data:\n{market_data}\n\nProvide comprehensive market analysis for each coin.")
        ])
        chain = prompt | llm
        analysis_result = await chain.ainvoke({"market_data": json.dumps(market_data, indent=2)})

        # Format markdown output
        report = []
        report.append(f"## 📊 Live Crypto Market Intelligence ({vs_currency.upper()})\n")
        report.append(f"*Updated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}*\n\n---\n")

        for coin_analysis in analysis_result.analysis:
            sentiment_emoji = "🟢" if coin_analysis.sentiment == "bullish" else ("🔴" if coin_analysis.sentiment == "bearish" else "🟡")
            report.append(f"### {sentiment_emoji} **{coin_analysis.coin.upper()}** — Sentiment: *{coin_analysis.sentiment.upper()}*")
            report.append(f"**Market Overview:** {coin_analysis.summary}\n")

            report.append("**Key Influencing Factors:**")
            for factor in coin_analysis.key_factors:
                report.append(f"- **{factor.factor}**: {factor.impact}")

            report.append("\n**Key Insights & Outlook:**")
            for insight in coin_analysis.insights:
                report.append(f"- {insight}")
            report.append("\n---\n")

        final_markdown = "\n".join(report)
        return final_markdown, table_rows

    except Exception as e:
        fallback_md = f"### Live Market Data Fetched\n*AI structured analysis encountered an error: {e}*"
        return fallback_md, table_rows


# ==============================================================================
# Tab 3: Adaptive RAG & Pinecone Knowledge Base
# ==============================================================================

def query_adaptive_rag(question: str):
    if not question or not question.strip():
        return "⚠️ Please ask a question.", "", "", "None"

    if not RAG_AVAILABLE:
        return "❌ Adaptive RAG module is not available.", "", "", "None"

    initial_state = {
        "question": question,
        "context": "",
        "is_relevant": False,
        "answer": "",
        "enriched_question": "",
        "web_results": ""
    }

    try:
        result = adaptive_rag.invoke(initial_state)

        answer = result.get("answer", "No answer generated.")
        source = "Pinecone HR Knowledge Base" if result.get("is_relevant") else "External Web Search (Tavily Fallback)"
        status_badge = "🟢 Pinecone Vector Search Relevant" if result.get("is_relevant") else "🟡 Pinecone Insufficient → Tavily Web Fallback"
        enriched = result.get("enriched_question", "")
        raw_context = result.get("context", "") or result.get("web_results", "")

        return answer, source, status_badge, enriched, raw_context
    except Exception as e:
        return f"❌ RAG Error: {str(e)}", "Error", "Failed", "", ""


# ==============================================================================
# Tab 4: Tavily Deep Web Search
# ==============================================================================

def run_tavily_search(query: str, search_depth: str, max_results: int):
    if not query or not query.strip():
        return "⚠️ Please enter a search query.", ""

    try:
        tavily = TavilySearch(max_results=int(max_results), search_depth=search_depth)
        raw_results = tavily.invoke(query)

        # Structure markdown output
        md_output = [f"## 🔍 Tavily Search Results for: *'{query}'*\n"]

        results_list = []
        if isinstance(raw_results, dict):
            results_list = raw_results.get("results", [])
        elif isinstance(raw_results, list):
            results_list = raw_results

        if not results_list:
            return f"No results found for '{query}'.", json.dumps(raw_results, indent=2)

        for idx, item in enumerate(results_list, 1):
            title = item.get("title", f"Result {idx}")
            url = item.get("url", "#")
            content = item.get("content", "")
            score = item.get("score", "N/A")

            md_output.append(f"### {idx}. [{title}]({url})")
            if score != "N/A":
                md_output.append(f"*Relevance Score: {score}*")
            md_output.append(f"> {content}\n")

        # Synthesize with LLM
        llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.1)
        summary_prompt = (
            f"Based on the following web search results, write a concise, well-structured answer with citations for the query: '{query}'\n\n"
            f"Search Results:\n{json.dumps(results_list, indent=2)}"
        )
        ai_synthesis = llm.invoke(summary_prompt).content

        full_output = f"### 💡 AI Executive Synthesis\n\n{ai_synthesis}\n\n---\n\n" + "\n".join(md_output)
        return full_output, json.dumps(raw_results, indent=2)

    except Exception as e:
        return f"❌ Search failed: {str(e)}", ""


# ==============================================================================
# Build Gradio UI
# ==============================================================================

custom_css = """
.status-box {
    background-color: #f8fafc;
    border-radius: 8px;
    padding: 16px;
    border: 1px solid #e2e8f0;
}
.metric-header {
    font-size: 1.15rem;
    font-weight: 600;
}
"""

with gr.Blocks(title="AI Engineering Multi-Agent & RAG Hub") as demo:
    gr.Markdown(
        """
        # 🚀 AI Engineering Multi-Agent & Adaptive RAG Platform
        ### Fully Integrated: **LangGraph Multi-Agent** • **CoinGecko Market Data** • **Pinecone Vector RAG** • **Tavily Live Search**
        """
    )

    with gr.Tabs():

        # ----------------------------------------------------------------------
        # TAB 1: LangGraph Multi-Agent Assistant
        # ----------------------------------------------------------------------
        with gr.Tab("🤖 LangGraph Multi-Agent Assistant"):
            gr.Markdown(
                """
                ### Intelligent Router & Domain Specialists
                The Router Agent dynamically analyzes incoming queries and routes them with conditional edges to:
                - 💰 **Crypto Agent** (`crypto_agent`): Uses live CoinGecko API data & crypto fundamentals.
                - 🚗 **Car Analyzer Agent** (`car_analyzer_agent`): Performs vehicle comparisons, specs & Sri Lankan marketplace listings.
                - 🌐 **General Agent** (`general_agent`): Handles programming, science, general questions & Tavily live web search.
                """
            )

            with gr.Row():
                with gr.Column(scale=4):
                    chatbot = gr.Chatbot(label="Conversation", height=450)
                    with gr.Row():
                        user_input = gr.Textbox(
                            placeholder="Ask a question (e.g. 'What is the price of Bitcoin?', 'Compare Prius vs Insight', 'Explain quantum computing')",
                            show_label=False,
                            scale=4
                        )
                        send_btn = gr.Button("Send", variant="primary", scale=1)

                    with gr.Row():
                        btn_crypto = gr.Button("💰 Bitcoin & Crypto Market", size="sm")
                        btn_car = gr.Button("🚗 Toyota Prius Analysis", size="sm")
                        btn_general = gr.Button("🌐 Latest AI Trends (Tavily)", size="sm")
                        btn_clear = gr.Button("🧹 Clear Chat", size="sm")

                with gr.Column(scale=2):
                    gr.Markdown("### 🔍 Execution Insights")
                    agent_badge = gr.Textbox(label="Active Agent Node", interactive=False)
                    routing_reason_box = gr.Textbox(label="Router Agent Decision Logic", lines=4, interactive=False)
                    gr.Markdown(
                        """
                        > **How LangGraph Routing Works:**
                        > 1. Request arrives at `router_node`.
                        > 2. Pydantic structured output predicts category.
                        > 3. `add_conditional_edges()` routes strictly to the specialized node.
                        > 4. Specialized tools are invoked autonomously before formulating the answer.
                        """
                    )

            # Event Handlers
            send_btn.click(
                run_multi_agent_chat,
                inputs=[user_input, chatbot],
                outputs=[user_input, chatbot, agent_badge, routing_reason_box]
            )
            user_input.submit(
                run_multi_agent_chat,
                inputs=[user_input, chatbot],
                outputs=[user_input, chatbot, agent_badge, routing_reason_box]
            )

            btn_crypto.click(
                lambda: "What is Bitcoin's current market cap and 24-hour price change?",
                outputs=[user_input]
            )
            btn_car.click(
                lambda: "Analyze the Toyota Prius hybrid performance, fuel efficiency, and market price in Sri Lanka.",
                outputs=[user_input]
            )
            btn_general.click(
                lambda: "What are the most significant breakthroughs in generative AI and agents in 2024-2025?",
                outputs=[user_input]
            )
            btn_clear.click(lambda: ([], "", ""), outputs=[chatbot, agent_badge, routing_reason_box])


        # ----------------------------------------------------------------------
        # TAB 2: CoinGecko Crypto Intelligence
        # ----------------------------------------------------------------------
        with gr.Tab("📈 CoinGecko Crypto Intelligence"):
            gr.Markdown(
                """
                ### Live Market Data & LLM Sentiment Analysis
                Directly fetches from `COINGECKO_URL` (`https://api.coingecko.com/api/v3/coins/markets`) and runs structured AI market sentiment analysis.
                """
            )
            with gr.Row():
                crypto_input = gr.Textbox(
                    label="Cryptocurrency IDs (comma-separated)",
                    value="bitcoin, ethereum, solana, cardano, ripple",
                    scale=3
                )
                currency_dropdown = gr.Dropdown(
                    label="Comparison Currency",
                    choices=["usd", "eur", "gbp", "lkr", "jpy"],
                    value="usd",
                    scale=1
                )
                analyze_crypto_btn = gr.Button("Analyze Live Markets", variant="primary", scale=1)

            crypto_table = gr.Dataframe(
                headers=["Coin", "Current Price", "24h Change", "Market Cap", "24h High", "24h Low"],
                datatype=["str", "str", "str", "str", "str", "str"],
                label="Live Market Metrics Table",
                interactive=False
            )
            crypto_markdown_output = gr.Markdown("Click **Analyze Live Markets** to generate real-time metrics and AI sentiment analysis.")

            analyze_crypto_btn.click(
                analyze_crypto_markets,
                inputs=[crypto_input, currency_dropdown],
                outputs=[crypto_markdown_output, crypto_table]
            )


        # ----------------------------------------------------------------------
        # TAB 3: Pinecone Adaptive RAG
        # ----------------------------------------------------------------------
        with gr.Tab("📚 Pinecone Adaptive RAG"):
            gr.Markdown(
                """
                ### Adaptive Retrieval-Augmented Generation
                Queries the **Pinecone Vector Store** (`hrdocument` index).
                If the document context contains the answer, it answers directly from Pinecone.
                If the context is insufficient, it **automatically routes to Tavily Web Search** to retrieve live external knowledge!
                """
            )
            with gr.Row():
                with gr.Column(scale=3):
                    rag_query_input = gr.Textbox(
                        label="Ask about HR Document or General Policies",
                        placeholder="e.g. 'What are workplace employment rules and dress code?' or 'What are 2025 HR remote work trends?'",
                        lines=2
                    )
                    rag_submit_btn = gr.Button("Run Adaptive RAG", variant="primary")

                    with gr.Row():
                        rag_sample_internal = gr.Button("📄 Workplace Rules (Pinecone)", size="sm")
                        rag_sample_safety = gr.Button("📄 Workplace Safety (Pinecone)", size="sm")
                        rag_sample_external = gr.Button("🌐 Future HR Trends (Tavily Fallback)", size="sm")

                    rag_answer_output = gr.Markdown("Submit a query to see the RAG response.")

                with gr.Column(scale=2):
                    rag_source_box = gr.Textbox(label="Retrieved Source", interactive=False)
                    rag_status_box = gr.Textbox(label="Validation & Routing Decision", interactive=False)
                    rag_enriched_box = gr.Textbox(label="LLM Enhanced Query", interactive=False)
                    with gr.Accordion("Raw Retrieved Chunks", open=False):
                        rag_raw_context = gr.Textbox(label="Context Chunks", lines=8, interactive=False)

            rag_submit_btn.click(
                query_adaptive_rag,
                inputs=[rag_query_input],
                outputs=[rag_answer_output, rag_source_box, rag_status_box, rag_enriched_box, rag_raw_context]
            )
            rag_sample_internal.click(
                lambda: "What specific workplace employment rules are employees expected to learn?",
                outputs=[rag_query_input]
            )
            rag_sample_safety.click(
                lambda: "What does the HR document state about workplace safety and emergency evacuation?",
                outputs=[rag_query_input]
            )
            rag_sample_external.click(
                lambda: "What are the latest worldwide HR trends in artificial intelligence and workforce automation for 2025?",
                outputs=[rag_query_input]
            )


        # ----------------------------------------------------------------------
        # TAB 4: Tavily Deep Web Search
        # ----------------------------------------------------------------------
        with gr.Tab("🔍 Tavily Deep Web Search"):
            gr.Markdown(
                """
                ### Real-Time Web Intelligence Powered by Tavily API
                Execute direct web queries with Tavily's search engine and get an executive AI synthesis of the findings.
                """
            )
            with gr.Row():
                tavily_query = gr.Textbox(
                    label="Search Query",
                    placeholder="e.g. 'Top computer science undergraduate scholarships 2025' or 'LangGraph vs CrewAI benchmarks'",
                    scale=3
                )
                tavily_depth = gr.Radio(
                    label="Search Depth",
                    choices=["basic", "advanced"],
                    value="basic",
                    scale=1
                )
                tavily_max_results = gr.Slider(
                    label="Max Results",
                    minimum=1,
                    maximum=10,
                    value=5,
                    step=1,
                    scale=1
                )
                tavily_search_btn = gr.Button("Search Web", variant="primary", scale=1)

            tavily_output = gr.Markdown("Enter a search term and click **Search Web**.")
            with gr.Accordion("Raw JSON Response", open=False):
                tavily_json = gr.Textbox(label="Raw JSON", lines=6, interactive=False)

            tavily_search_btn.click(
                run_tavily_search,
                inputs=[tavily_query, tavily_depth, tavily_max_results],
                outputs=[tavily_output, tavily_json]
            )


        # ----------------------------------------------------------------------
        # TAB 5: System Status & API Keys Dashboard
        # ----------------------------------------------------------------------
        with gr.Tab("⚙️ System Status & API Verification"):
            gr.Markdown(
                """
                ### Connected Services Status
                Verify that all four required APIs and environment variables are online and functioning properly.
                """
            )
            refresh_status_btn = gr.Button("🔄 Run Diagnostic & Test Connections", variant="secondary")
            status_markdown = gr.Markdown(check_api_status())

            refresh_status_btn.click(check_api_status, outputs=[status_markdown])

            gr.Markdown(
                """
                ---
                ### Configured Environment Variables Summary
                | Variable | Description | Value |
                | :--- | :--- | :--- |
                | `OPENAI_API_KEY` | OpenAI API authentication for LLMs and embeddings | `sk-proj-cBcg...4p0A` |
                | `COINGECKO_URL` | Endpoint for cryptocurrency prices and markets | `https://api.coingecko.com/api/v3/coins/markets` |
                | `PINECONE_API_KEY` | Pinecone Serverless vector database | `pcsk_5YUU...MrPv` (`hrdocument` index) |
                | `TAVILY_API_KEY` | Tavily live internet search API | `tvly-dev-1k...9jMx` |
                """
            )

    gr.Markdown(
        """
        ---
        <div style="text-align: center; color: #64748b; font-size: 0.9rem;">
        Day 9 LangGraph Multi-Agent & RAG Platform • Gradio UI • Powered by OpenAI, CoinGecko, Pinecone & Tavily
        </div>
        """
    )


if __name__ == "__main__":
    port = int(os.getenv("GRADIO_PORT", 7860))
    print(f"Starting Gradio UI on port {port}...")
    demo.launch(server_name="127.0.0.1", server_port=port, share=False, theme=gr.themes.Soft(), css=custom_css)
