from langchain_tavily import TavilySearch
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_tavily import TavilySearch
from langchain.agents import create_agent

load_dotenv()

search_tool = TavilySearch(
    max_results=5,
    topic="general",
    include_answer=False,
    include_raw_content=False,
    # include_images=False,
    # include_image_descriptions=False,
    # search_depth="basic",
    # time_range="day",
    # include_domains=None,
    # exclude_domains=None
)


def web_searching(query:str) -> list[dict]:
    response = search_tool.invoke(query)

    results = [{'title': item['title'],
            'url': item['url'],
            'content': item['content'],
            'score': item['score']} for item in response['results']]
    return results


# # using the tool with an Agent:

# model = ChatGoogleGenerativeAI(
#     model="gemini-3-flash-preview",
#     temperature=0.0, 
#     max_tokens=None,
#     timeout=None,
#     max_retries=2,
#     # other params...
# )



# agent = create_agent(model, [search_tool])

# user_input = "What nation hosted the Euro 2024? Include only wikipedia sources."

# # Streaming response
# for step in agent.stream(
#     {"messages": user_input},
#     stream_mode="values",
# ):
#   # print to the console
#   step["messages"][-1].pretty_print()






