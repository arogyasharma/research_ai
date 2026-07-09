from agents import build_reader_agent, build_search_agent, writer_chain, critic_chain
from langchain_core.messages import HumanMessage

def run_research_pipeline(topic : str) -> dict:

    state = {}

    # Step 1 : search agent working
    print("\n"+" ="*50)
    print("Step 1. Search agent is working...")
    print("="*50)

    search_agent = build_search_agent()
    search_result = search_agent.invoke({
        "messages" : [HumanMessage(content=f"Find recent, reliable and detailed information about : {topic}")]
    })
    
    state["search_results"] = search_result["messages"][-1].content
    print("\n Search Results",state["search_results"])

    # Step 2 : reader agent working
    print("\n"+" ="*50)
    print("Step 2. Reader agent is working...")
    print("="*50)

    reader_agent = build_reader_agent()
    reader_result = reader_agent.invoke({
        "messages" : [HumanMessage(content=
        f"Read the search results and extract all information about the topic: '{topic}',"
        f"Pick the most relevant url and scrape it for deeper content\n\n"
        f"Search results:\n{state['search_results'][:800]}"
        )]
    })

    state["reader_result"] = reader_result["messages"][-1].content
    print("\n Reader Result",state["reader_result"])


    # Step 3: Writer chain
    print("\n"+" ="*50)
    print("Step 3. Writer chain working...")
    print(" ="*50)

    research_combined = (
        f"Search Results : \n {state['search_results']}\n\n"
        f"Scraped Content : \n {state['reader_result']}\n\n" 
    )

    state["report"] = writer_chain.invoke({
     "topic" : topic,
     "research":research_combined    
    })
    print("\n Final Report\n", state["report"])


    # Step 4 : Critic agent working
    print("\n"+" ="*50)
    print("Step 4. Critic agent working...")
    print(" ="*50)

    state["feedback"] = critic_chain.invoke({
        "report" : state["report"],
    })

    print("\n Critic Report\n",state["feedback"])
    return state

if __name__ == "__main__":
    topic = input("\n Enter research topic: ")
    run_research_pipeline(topic)



    
