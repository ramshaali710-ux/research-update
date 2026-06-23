
import streamlit as st
import requests
import time

st.set_page_config(
    page_title="Research Summarizer",
    page_icon="📄",
    layout="wide"
)

st.title("📄 AI Research Paper Summarizer")
st.caption("Powered by PubMed + AI | Built by Ramsha")

with st.sidebar:
    st.header("About")
    st.info("Built by Ramsha — Biochemistry Graduate")
    st.success("Summarize any research paper!")
    st.warning("Powered by PubMed Database")
    
    st.header("How to Use")
    st.write("1. Enter research topic")
    st.write("2. Select number of papers")
    st.write("3. Click Summarize!")
    st.write("4. Get simple summaries!")
    
    st.header("Popular Topics")
    topics = [
        "Diabetes treatment Pakistan",
        "COVID-19 vaccine",
        "Cancer immunotherapy",
        "Blood pH disorders",
        "Hepatitis B Pakistan",
        "Biochemistry education"
    ]
    for topic in topics:
        if st.button(topic, key=topic):
            st.session_state.topic = topic

st.header("Summarize Research Papers")

col1, col2 = st.columns([3,1])

with col1:
    research_topic = st.text_input(
        "Enter research topic:",
        placeholder="e.g. Type 2 Diabetes treatment 2024"
    )

with col2:
    num_papers = st.selectbox(
        "Papers:",
        [3, 5, 10]
    )

def get_simple_summary(abstract):
    if not abstract:
        return "Abstract not available for this paper."
    
    sentences = abstract.split(".")
    
    summary_parts = []
    
    keywords = ["found", "results", "showed", "demonstrated",
                "concluded", "significant", "patients", 
                "treatment", "study", "method"]
    
    for sentence in sentences:
        sentence = sentence.strip()
        if len(sentence) > 30:
            for keyword in keywords:
                if keyword.lower() in sentence.lower():
                    summary_parts.append(sentence)
                    break
    
    if summary_parts:
        return ". ".join(summary_parts[:3]) + "."
    else:
        return abstract[:300] + "..."

if st.button("Summarize Papers!", type="primary"):
    if research_topic:
        with st.spinner(f"Searching PubMed for {research_topic}..."):
            try:
                search_response = requests.get(
                    "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
                    f"?db=pubmed&term={research_topic}&retmax={num_papers}&retmode=json",
                    timeout=15
                )
                search_data = search_response.json()
                ids = search_data["esearchresult"]["idlist"]
                total = search_data["esearchresult"]["count"]
                
                st.success(f"Found {total} papers! Summarizing top {len(ids)}...")
                
                for i, paper_id in enumerate(ids, 1):
                    time.sleep(0.5)
                    
                    try:
                        detail_response = requests.get(
                            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
                            f"?db=pubmed&id={paper_id}&retmode=xml&rettype=abstract",
                            timeout=15
                        )
                        
                        summary_response = requests.get(
                            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
                            f"?db=pubmed&id={paper_id}&retmode=json",
                            timeout=15
                        )
                        
                        paper = summary_response.json()["result"][paper_id]
                        
                        st.divider()
                        st.subheader(f"Paper {i}")
                        
                        col1, col2 = st.columns([2,1])
                        
                        with col1:
                            st.write("Title:", paper["title"])
                            st.write("Journal:", paper["fulljournalname"])
                            st.write("Date:", paper["pubdate"])
                            if paper["authors"]:
                                st.write("Authors:", 
                                    paper["authors"][0]["name"] + " et al.")
                        
                        with col2:
                            st.metric("PubMed ID", paper_id)
                            st.markdown(
                                f"[Read Full Paper](https://pubmed.ncbi.nlm.nih.gov/{paper_id}/)"
                            )
                        
                        xml_text = detail_response.text
                        
                        abstract_start = xml_text.find("<AbstractText>")
                        abstract_end = xml_text.find("</AbstractText>")
                        
                        if abstract_start != -1 and abstract_end != -1:
                            abstract = xml_text[abstract_start+14:abstract_end]
                            abstract = abstract.replace("<![CDATA[", "").replace("]]>", "")
                            
                            with st.expander("Simple Summary"):
                                st.info("What this paper says in simple words:")
                                summary = get_simple_summary(abstract)
                                st.write(summary)
                            
                            with st.expander("Full Abstract"):
                                st.write(abstract[:500] + "...")
                        else:
                            st.info("Abstract not available for this paper")
                            
                    except Exception as e:
                        st.warning(f"Could not load Paper {i}")
                        
            except Exception as e:
                st.error("Search failed! Please try again.")
    else:
        st.warning("Please enter a research topic!")

st.divider()
st.caption("AI Research Summarizer — Helping scientists read faster!")
