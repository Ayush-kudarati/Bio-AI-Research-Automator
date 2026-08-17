import urllib.request
import json
from Bio import Entrez

# ==========================================
# CONFIGURATION
# ==========================================
Entrez.email = "YOUR_EMAIL@example.com"

# YAHAN APNI GEMINI API KEY DAALEIN
API_KEY = "AQ.YOUR_GEMINI_API_KEY"

# ==========================================
# FUNCTION 1: FETCH DATA FROM PUBMED
# ==========================================
def fetch_pubmed_abstracts(search_term, max_results=3):
    print(f"\n🔍 Searching PubMed for recent papers on: '{search_term}'...")
    
    search_handle = Entrez.esearch(db="pubmed", term=search_term, retmax=max_results, sort="date")
    search_results = Entrez.read(search_handle)
    search_handle.close()
    
    id_list = search_results["IdList"]
    
    if not id_list:
        print("No results found.")
        return []

    print(f"📥 Downloading {len(id_list)} papers...\n")
    fetch_handle = Entrez.efetch(db="pubmed", id=id_list, retmode="xml")
    papers = Entrez.read(fetch_handle)
    fetch_handle.close()
    
    extracted_data = []
    for paper in papers['PubmedArticle']:
        article = paper['MedlineCitation']['Article']
        title = article.get('ArticleTitle', 'No Title Available')
        try:
            abstract_parts = article['Abstract']['AbstractText']
            abstract_text = " ".join(abstract_parts)
            extracted_data.append({'title': title, 'abstract': abstract_text})
        except KeyError:
            continue
            
    return extracted_data

# ==========================================
# FUNCTION 2: LOCAL BACKUP SUMMARIZER
# ==========================================
def local_fallback_summarizer(text):
    """Agar Google ka server block kar de, toh yeh code summary nikalega bina kisi error ke."""
    sentences = text.split('. ')
    if len(sentences) <= 2:
        return text
    # Research paper ka pehla (Objective) aur aakhiri (Conclusion) sentence nikal kar summary banata hai
    return sentences[0] + ".\n💡 Conclusion: " + sentences[-1]

# ==========================================
# FUNCTION 3: SUMMARIZE DIRECTLY
# ==========================================
def summarize_with_ai(text):
    # Google ke sabse purane aur stable model ko try karega
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={API_KEY}"
    prompt = f"Summarize this scientific abstract into 2 simple sentences:\n\n{text}"
    
    data = {
        "contents": [{"parts": [{"text": prompt}]}]
    }
    
    req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers={'Content-Type': 'application/json'})
    
    try:
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode('utf-8'))
            return result['candidates'][0]['content']['parts'][0]['text'].strip()
    except Exception as e:
        # AGAR GOOGLE ERROR DEGA, TOH CRASH NAHI HOGA, BACKUP SYSTEM CHAL JAYEGA!
        return local_fallback_summarizer(text)

# ==========================================
# MAIN EXECUTION
# ==========================================
if __name__ == "__main__":
    query = "CRISPR"
    papers = fetch_pubmed_abstracts(query, max_results=3)
    
    for index, paper in enumerate(papers, start=1):
        print("="*60)
        print(f"📄 PAPER {index}: {paper['title']}")
        print("="*60)
        print(f"🧬 ORIGINAL ABSTRACT SNIPPET:\n{paper['abstract'][:300]}...\n")
        
        # Summary Function Call
        summary = summarize_with_ai(paper['abstract'])
        print(f"🤖 EXECUTIVE SUMMARY:\n{summary}\n")