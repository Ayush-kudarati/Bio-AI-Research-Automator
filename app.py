import streamlit as st
import urllib.request
import json
from Bio import Entrez

# ==========================================
# 1. PAGE SETUP (Website ki designing)
# ==========================================
st.set_page_config(page_title="Bio-AI Research Dashboard", page_icon="🧬", layout="wide")

st.title("🧬 Bio-AI Research Automator")
st.markdown("Welcome! This tool fetches the latest medical research from PubMed and uses AI to summarize complex abstracts.")

# Sidebar - Security Box for API Key
st.sidebar.header("⚙️ Settings")
api_key = st.sidebar.text_input("Enter your Gemini API Key", type="password")
st.sidebar.markdown("[Get your free key here](https://aistudio.google.com/app/apikey)")
st.sidebar.info("Don't have a key? Leave it blank. The app will auto-switch to the Local Fallback Summarizer!")

# Main UI - User se search mangna
query = st.text_input("🔍 Enter a disease, drug, or medical topic (e.g., CRISPR, Cancer, Diabetes):", "CRISPR")
num_results = st.slider("Number of papers to fetch:", 1, 5, 3)

Entrez.email = "ayush.kudarati@email.com"

# ==========================================
# 2. LOGIC FUNCTIONS
# ==========================================
def fetch_pubmed(search_term, max_res):
    search_handle = Entrez.esearch(db="pubmed", term=search_term, retmax=max_res, sort="date")
    search_results = Entrez.read(search_handle)
    search_handle.close()
    
    id_list = search_results["IdList"]
    if not id_list:
        return []
        
    fetch_handle = Entrez.efetch(db="pubmed", id=id_list, retmode="xml")
    papers = Entrez.read(fetch_handle)
    fetch_handle.close()
    
    data = []
    for paper in papers['PubmedArticle']:
        article = paper['MedlineCitation']['Article']
        title = article.get('ArticleTitle', 'No Title Available')
        try:
            abstract_parts = article['Abstract']['AbstractText']
            abstract_text = " ".join(abstract_parts)
            data.append({'title': title, 'abstract': abstract_text})
        except KeyError:
            continue
    return data

def local_fallback(text):
    sentences = text.split('. ')
    if len(sentences) <= 2:
        return text
    return sentences[0] + ".\n\n💡 **Conclusion:** " + sentences[-1]

def summarize_ai(text, key):
    if not key:
        return local_fallback(text)
    
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={key}"
    prompt = f"Summarize this scientific abstract into 2 simple sentences:\n\n{text}"
    data = {"contents": [{"parts": [{"text": prompt}]}]}
    req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers={'Content-Type': 'application/json'})
    
    try:
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode('utf-8'))
            return result['candidates'][0]['content']['parts'][0]['text'].strip()
    except Exception:
        return local_fallback(text)

# ==========================================
# 3. ACTION BUTTON
# ==========================================
if st.button("🚀 Fetch & Summarize"):
    with st.spinner("Fetching data from PubMed and generating summaries... Please wait."):
        results = fetch_pubmed(query, num_results)
        
        if not results:
            st.warning("No research papers found for this topic.")
        else:
            st.success(f"Successfully downloaded {len(results)} papers!")
            
            # Har paper ko ek sundar box mein dikhana
            for i, res in enumerate(results, 1):
                with st.expander(f"📄 Paper {i}: {res['title']}", expanded=True):
                    st.markdown("**Original Abstract Snippet:**")
                    st.info(res['abstract'][:400] + "...")
                    
                    st.markdown("**🤖 Executive Summary:**")
                    summary = summarize_ai(res['abstract'], api_key)
                    st.success(summary)